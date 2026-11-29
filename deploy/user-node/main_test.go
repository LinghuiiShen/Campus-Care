package main

import (
	"crypto/tls"
	"crypto/x509"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"tailscale.com/feature/buildfeatures"
)

type roundTripFunc func(*http.Request) (*http.Response, error)

func (f roundTripFunc) RoundTrip(r *http.Request) (*http.Response, error) { return f(r) }

func TestOnlyFixedProjectRoutesReachBackend(t *testing.T) {
	received := make(chan *http.Request, 2)
	transport := roundTripFunc(func(r *http.Request) (*http.Response, error) {
		received <- r.Clone(r.Context())
		return &http.Response{StatusCode: 200, Header: make(http.Header), Body: io.NopCloser(strings.NewReader("ok"))}, nil
	})
	handler := projectHandlerWithTransport(transport)
	for _, path := range []string{"/", "/.env", "/api/pull", "/v1/chat/completions", "/api/status?url=http://evil.example"} {
		r := httptest.NewRequest("GET", path, nil)
		r.Header.Set("Authorization", "Bearer test")
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		if w.Code != 404 && w.Code != 403 {
			t.Fatalf("route %s accepted: %d", path, w.Code)
		}
	}
	r := httptest.NewRequest("GET", "/api/status", nil)
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, r)
	if w.Code != 401 {
		t.Fatal("missing credential accepted")
	}
	r = httptest.NewRequest("GET", "/api/status", nil)
	r.Header.Set("Authorization", "Bearer test")
	r.Header.Set("X-Forwarded-Host", "evil.example")
	r.Header.Set("X-Forwarded-For", "127.0.0.1")
	w = httptest.NewRecorder()
	handler.ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatal(w.Code)
	}
	captured := <-received
	if captured.Host != "127.0.0.1:8770" || captured.Header.Get("X-Forwarded-Host") != "" || captured.Header.Get("X-Forwarded-For") != "" {
		t.Fatal("proxy destination or forwarding headers changed")
	}
	select {
	case <-received:
		t.Fatal("an unapproved route reached the backend")
	default:
	}
}

func TestPrivateTLSRequiresProjectTrustAndCorrectHostname(t *testing.T) {
	dir := t.TempDir()
	cert, err := leafCertificate(dir, "campus-care-project.example.ts.net", []net.IP{net.ParseIP("127.0.0.1")})
	if err != nil {
		t.Fatal(err)
	}
	server := httptest.NewUnstartedServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { _, _ = io.WriteString(w, "trusted") }))
	server.TLS = &tls.Config{MinVersion: tls.VersionTLS13, Certificates: []tls.Certificate{cert}}
	server.StartTLS()
	defer server.Close()
	ca, err := os.ReadFile(filepath.Join(dir, "project-ca.crt"))
	if err != nil {
		t.Fatal(err)
	}
	roots := x509.NewCertPool()
	if !roots.AppendCertsFromPEM(ca) {
		t.Fatal("invalid CA")
	}
	client := &http.Client{Transport: &http.Transport{TLSClientConfig: &tls.Config{RootCAs: roots, MinVersion: tls.VersionTLS13}}}
	response, err := client.Get(server.URL)
	if err != nil {
		t.Fatal(err)
	}
	response.Body.Close()
	wrongName := &http.Client{Transport: &http.Transport{TLSClientConfig: &tls.Config{RootCAs: roots, ServerName: "unrelated.example"}}}
	if response, err = wrongName.Get(server.URL); err == nil {
		response.Body.Close()
		t.Fatal("wrong hostname accepted")
	}
	untrusted := &http.Client{Transport: &http.Transport{TLSClientConfig: &tls.Config{RootCAs: x509.NewCertPool()}}}
	if response, err = untrusted.Get(server.URL); err == nil {
		response.Body.Close()
		t.Fatal("untrusted certificate accepted")
	}
}

func TestTrustAnchorIsReusedAndPartialStateIsNotOverwritten(t *testing.T) {
	dir := t.TempDir()
	first, _, err := privateCA(dir)
	if err != nil {
		t.Fatal(err)
	}
	second, _, err := privateCA(dir)
	if err != nil {
		t.Fatal(err)
	}
	if string(first.Raw) != string(second.Raw) {
		t.Fatal("CA rotated")
	}
	info, err := os.Stat(filepath.Join(dir, "project-ca.key"))
	if err != nil {
		t.Fatal(err)
	}
	if info.Mode().Perm() != 0600 {
		t.Fatal("private key permissions")
	}
	if err = os.Remove(filepath.Join(dir, "project-ca.key")); err != nil {
		t.Fatal(err)
	}
	if _, _, err = privateCA(dir); err == nil {
		t.Fatal("partial state overwritten")
	}
}

func TestRequiredAdministrativeAndFileFeaturesAreOmitted(t *testing.T) {
	if buildfeatures.HasSSH || buildfeatures.HasTaildrop || buildfeatures.HasDrive || buildfeatures.HasWebClient {
		t.Fatal("stripped build tags are required")
	}
	r := httptest.NewRequest("POST", "/api/generate", strings.NewReader("{}"))
	r.Header.Set("Authorization", "Bearer test")
	r.Header.Set("Origin", "https://unrelated.example")
	w := httptest.NewRecorder()
	projectHandler().ServeHTTP(w, r)
	if w.Code != 403 {
		t.Fatal("browser origin accepted")
	}
}
