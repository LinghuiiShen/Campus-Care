// A dedicated tsnet HTTPS node. It never forwards arbitrary TCP ports.
package main

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/json"
	"encoding/pem"
	"flag"
	"fmt"
	"io"
	"log"
	"math/big"
	"net"
	"net/http"
	"net/http/httputil"
	"net/url"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
	"time"

	"tailscale.com/feature/buildfeatures"
	"tailscale.com/net/netns"
	"tailscale.com/tsnet"
)

const upstream = "http://127.0.0.1:8770"

func projectHandler() http.Handler {
	return projectHandlerWithTransport(&http.Transport{
		Proxy: nil, DialContext: (&net.Dialer{Timeout: 3 * time.Second}).DialContext,
		ResponseHeaderTimeout: 50 * time.Second, MaxConnsPerHost: 12,
		MaxIdleConnsPerHost: 2, IdleConnTimeout: 10 * time.Second,
	})
}

func projectHandlerWithTransport(transport http.RoundTripper) http.Handler {
	target, _ := url.Parse(upstream)
	proxy := &httputil.ReverseProxy{
		Rewrite: func(r *httputil.ProxyRequest) {
			r.SetURL(target)
			r.Out.Host = target.Host
			r.Out.Header.Del("Forwarded")
			r.Out.Header.Del("X-Forwarded-For")
			r.Out.Header.Del("X-Forwarded-Host")
			r.Out.Header.Del("X-Forwarded-Proto")
		},
		Transport: transport,
		ErrorHandler: func(w http.ResponseWriter, r *http.Request, err error) {
			http.Error(w, "Project service unavailable", http.StatusServiceUnavailable)
		},
		ErrorLog: log.New(io.Discard, "", 0),
	}
	slots := make(chan struct{}, 12)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		if r.URL.RawQuery != "" || r.URL.RawPath != "" || r.Header.Get("Origin") != "" {
			http.Error(w, "Unsupported project request", http.StatusForbidden)
			return
		}
		valid := (r.URL.Path == "/api/status" && r.Method == "GET") ||
			(r.URL.Path == "/api/generate" && r.Method == "POST")
		if !valid {
			http.NotFound(w, r)
			return
		}
		if len(r.Header.Values("Authorization")) != 1 {
			http.Error(w, "Member credential required", http.StatusUnauthorized)
			return
		}
		if r.Method == "POST" && (r.ContentLength <= 0 || r.ContentLength > 20000) {
			http.Error(w, "Request size rejected", http.StatusRequestEntityTooLarge)
			return
		}
		select {
		case slots <- struct{}{}:
			defer func() { <-slots }()
		default:
			http.Error(w, "Project busy", http.StatusServiceUnavailable)
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, 20000)
		proxy.ServeHTTP(w, r)
	})
}

func privateCA(dir string) (*x509.Certificate, *ecdsa.PrivateKey, error) {
	certPath, keyPath := filepath.Join(dir, "project-ca.crt"), filepath.Join(dir, "project-ca.key")
	certPEM, certErr := os.ReadFile(certPath)
	keyPEM, keyErr := os.ReadFile(keyPath)
	if certErr == nil && keyErr == nil {
		certBlock, _ := pem.Decode(certPEM)
		keyBlock, _ := pem.Decode(keyPEM)
		if certBlock == nil || keyBlock == nil {
			return nil, nil, fmt.Errorf("invalid CA files")
		}
		cert, err := x509.ParseCertificate(certBlock.Bytes)
		if err != nil {
			return nil, nil, err
		}
		key, err := x509.ParseECPrivateKey(keyBlock.Bytes)
		return cert, key, err
	}
	if !os.IsNotExist(certErr) || !os.IsNotExist(keyErr) {
		return nil, nil, fmt.Errorf("incomplete CA files; inspect instead of overwriting")
	}
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		return nil, nil, err
	}
	serial, err := rand.Int(rand.Reader, new(big.Int).Lsh(big.NewInt(1), 128))
	if err != nil {
		return nil, nil, err
	}
	template := &x509.Certificate{
		SerialNumber: serial,
		Subject:      pkix.Name{CommonName: "Campus Care private project CA"},
		NotBefore:    time.Now().Add(-5 * time.Minute), NotAfter: time.Now().AddDate(1, 0, 0),
		IsCA: true, BasicConstraintsValid: true,
		KeyUsage:       x509.KeyUsageCertSign | x509.KeyUsageCRLSign,
		MaxPathLenZero: true,
	}
	der, err := x509.CreateCertificate(rand.Reader, template, template, &key.PublicKey, key)
	if err != nil {
		return nil, nil, err
	}
	encodedKey, err := x509.MarshalECPrivateKey(key)
	if err != nil {
		return nil, nil, err
	}
	// Exclusive creation prevents accidental rotation of the trust anchor.
	for path, data := range map[string][]byte{
		keyPath:  pem.EncodeToMemory(&pem.Block{Type: "EC PRIVATE KEY", Bytes: encodedKey}),
		certPath: pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der}),
	} {
		f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if err != nil {
			return nil, nil, err
		}
		_, writeErr := f.Write(data)
		closeErr := f.Close()
		if writeErr != nil {
			return nil, nil, writeErr
		}
		if closeErr != nil {
			return nil, nil, closeErr
		}
	}
	cert, err := x509.ParseCertificate(der)
	return cert, key, err
}

func leafCertificate(dir, hostname string, addresses []net.IP) (tls.Certificate, error) {
	ca, caKey, err := privateCA(dir)
	if err != nil {
		return tls.Certificate{}, err
	}
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		return tls.Certificate{}, err
	}
	serial, err := rand.Int(rand.Reader, new(big.Int).Lsh(big.NewInt(1), 128))
	if err != nil {
		return tls.Certificate{}, err
	}
	template := &x509.Certificate{
		SerialNumber: serial, Subject: pkix.Name{CommonName: hostname},
		NotBefore: time.Now().Add(-5 * time.Minute), NotAfter: time.Now().AddDate(0, 1, 0),
		DNSNames: []string{hostname}, IPAddresses: addresses,
		KeyUsage: x509.KeyUsageDigitalSignature, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth},
	}
	der, err := x509.CreateCertificate(rand.Reader, template, ca, &key.PublicKey, caKey)
	if err != nil {
		return tls.Certificate{}, err
	}
	keyDER, err := x509.MarshalECPrivateKey(key)
	if err != nil {
		return tls.Certificate{}, err
	}
	return tls.X509KeyPair(pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der}),
		pem.EncodeToMemory(&pem.Block{Type: "EC PRIVATE KEY", Bytes: keyDER}))
}

func run() error {
	if buildfeatures.HasSSH || buildfeatures.HasTaildrop || buildfeatures.HasDrive || buildfeatures.HasWebClient {
		return fmt.Errorf("required stripped-feature build tags are missing; refusing to start")
	}
	// This embedded node creates no kernel TUN or routes. Use normal host
	// routing rather than privileged bypass marks/device binding inside bwrap.
	netns.SetEnabled(false)
	state := flag.String("state-dir", "/state", "Private project node state")
	flag.Parse()
	if err := os.MkdirAll(*state, 0700); err != nil {
		return err
	}
	ctx, cancel := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer cancel()
	node := &tsnet.Server{Dir: *state, Hostname: "campus-care-project", RunWebClient: false,
		Logf: func(format string, values ...any) {
			line := fmt.Sprintf(format, values...)
			if strings.Contains(strings.ToLower(line), "error") || strings.Contains(strings.ToLower(line), "fail") {
				log.Printf("Node connectivity: %s", line)
			}
		},
	}
	defer node.Close()
	status, err := node.Up(ctx)
	if err != nil {
		return err
	}
	hostname := strings.TrimSuffix(status.Self.DNSName, ".")
	addresses := []net.IP{}
	ips := []string{}
	for _, ip := range status.TailscaleIPs {
		addresses = append(addresses, net.IP(ip.AsSlice()))
		ips = append(ips, ip.String())
	}
	cert, err := leafCertificate(*state, hostname, addresses)
	if err != nil {
		return err
	}
	info, _ := json.MarshalIndent(map[string]any{"hostname": hostname, "ips": ips,
		"https_port": 443, "open": false, "tls_trust": "project-ca.crt", "transport": "tsnet"}, "", "  ")
	if err := os.WriteFile(filepath.Join(*state, "node-status.json"), info, 0600); err != nil {
		return err
	}
	log.Printf("Project node registered; HTTPS remains closed until the owner enables it.")
	for {
		if _, err := os.Stat(filepath.Join(*state, "https-enabled")); err == nil {
			break
		}
		select {
		case <-ctx.Done():
			return nil
		case <-time.After(time.Second):
		}
	}
	listener, err := node.Listen("tcp", ":443")
	if err != nil {
		return err
	}
	defer listener.Close()
	tlsListener := tls.NewListener(listener, &tls.Config{MinVersion: tls.VersionTLS13, Certificates: []tls.Certificate{cert}})
	server := &http.Server{Handler: projectHandler(), ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout: 10 * time.Second, WriteTimeout: 60 * time.Second, IdleTimeout: 15 * time.Second,
		MaxHeaderBytes: 8192, ErrorLog: log.New(io.Discard, "", 0)}
	info, _ = json.MarshalIndent(map[string]any{"hostname": hostname, "ips": ips,
		"https_port": 443, "open": true, "tls_trust": "project-ca.crt", "transport": "tsnet"}, "", "  ")
	if err := os.WriteFile(filepath.Join(*state, "node-status.json"), info, 0600); err != nil {
		return err
	}
	log.Printf("Private project HTTPS enabled on dedicated node; no host TCP listener or port forwarding.")
	go func() {
		<-ctx.Done()
		shutdown, done := context.WithTimeout(context.Background(), 5*time.Second)
		defer done()
		_ = server.Shutdown(shutdown)
	}()
	err = server.Serve(tlsListener)
	if err == http.ErrServerClosed {
		return nil
	}
	return err
}

func main() {
	if err := run(); err != nil {
		log.Printf("Project node stopped: %v", err)
		os.Exit(1)
	}
}
