'use strict';

const $ = id => document.getElementById(id);
const copy = {
  en: {
    assistant: 'Campus health assistant', takeaway: 'What to know', nextStep: 'A practical next step', followUp: 'One thing to check',
    visitAction: 'Turn this chat into visit notes', idle: 'Ready to help', recordingNow: 'Recording',
    language: 'Language', reset: 'New chat', title: 'How can we help today?',
    intro: 'Ask a health question, find campus services, or prepare for a visit.',
    clinic: 'Book a campus clinic visit', clinicQuestion: 'How do students usually book a campus clinic visit?',
    example: 'Ask about a common cold', exampleQuestion: 'How does the common cold spread?',
    question: 'Your question', placeholder: 'Ask a health question, or paste an image…', remove: 'Remove',
    record: 'Record', stop: 'Stop recording', audio: 'Audio file', photo: 'Photo', search: 'Web search',
    auto: 'Web · Auto', online: 'Web · On', offline: 'Web · Off', send: 'Send',
    privacy: 'General health information and visit preparation. Text and selected media are sent to the model provider.',
    notes: 'Visit notes', 'notes-intro': 'Organize what you shared into a short, editable note to take to your visit.',
    prepare: 'Prepare visit notes', copy: 'Copy notes', copied: 'Copied',
    thinking: 'Preparing a reply…', searching: 'Checking official sources…', transcribing: 'Transcribing with Qwen…',
    listening: 'Recording… Stop to transcribe with Qwen. Limit: 45 seconds.',
    transcriptReady: 'Check the transcript, then send it when ready.', speechPreparing: 'Preparing a spoken version…',
    speak: 'Read aloud', stopSpeech: 'Stop reading', spokenVersion: 'Spoken version', speaking: 'Reading aloud…',
    noVoice: 'Audio playback is unavailable. You can read the spoken version below.',
    sources: 'Sources', webSource: 'Web search', localSource: 'Local reference', officialSource: 'Official resource',
    noWeb: 'The search did not return a usable official source.',
    retry: 'Try again', readyError: 'Set your OpenRouter key in .env and restart Campus Care.',
    error: 'Campus Care could not complete this request. Try again.',
    recordingError: 'Couldn’t access your microphone. You can upload an audio file instead.',
    audioError: 'Couldn’t read this recording. Try a WAV or M4A file under 45 seconds.',
    audioBalance: 'Voice transcription requires at least US$0.50 in available OpenRouter credits. Text chat is still available.',
    photoError: 'Choose a JPEG, PNG, or WebP image under 2 MB.',
    notesBusy: 'Preparing visit notes…', notesEmpty: 'No visit details yet. Describe what you want to discuss.',
    notesReady: 'Review the notes and edit anything you want to change.', notesStale: 'New message. Prepare again to update the notes.',
    concern: 'Main concern', duration: 'Duration', symptoms: 'Reported symptoms', changes: 'Changes',
    impact: 'Impact on daily life', questions: 'Questions to ask',
  },
  'zh-Hans': {
    assistant: '校园健康助手', takeaway: '先说重点', nextStep: '你可以先做', followUp: '想确认一件事',
    visitAction: '把这段对话整理成就诊笔记', idle: '随时可以提问', recordingNow: '正在录音',
    language: '语言', reset: '新对话', title: '今天想了解什么？', intro: '查健康信息、找校园医疗服务，或准备就诊。',
    clinic: '预约校医', clinicQuestion: '学校的校医一般怎么预约？', example: '了解普通感冒', exampleQuestion: '普通感冒是怎么传播的？',
    question: '你的问题', placeholder: '输入健康问题，或粘贴图片…', remove: '移除', record: '录音', stop: '结束录音',
    audio: '音频文件', photo: '照片', search: '联网搜索', auto: '联网 · 自动', online: '联网 · 开启', offline: '联网 · 关闭', send: '发送',
    privacy: '提供健康信息和就诊准备。文字及所选媒体将发送给模型服务。',
    notes: '就诊笔记', 'notes-intro': '将你提供的信息整理成可编辑的笔记，方便就诊时使用。', prepare: '整理就诊笔记',
    copy: '复制笔记', copied: '已复制', thinking: '正在准备回复…', searching: '正在查找官方资料…',
    transcribing: 'Qwen 正在转写…', listening: '正在录音，最长 45 秒。结束后由 Qwen 转写。',
    transcriptReady: '核对识别结果，确认后再发送。', speechPreparing: '正在生成口语版…',
    speak: '朗读', stopSpeech: '停止朗读', spokenVersion: '口语版', speaking: '正在朗读…',
    noVoice: '暂时无法播放声音，可以查看下方口语版。', sources: '参考来源',
    webSource: '联网', localSource: '本地资料', officialSource: '官方入口', noWeb: '本次未取得可用的官方搜索来源。',
    retry: '重试', readyError: '请在 .env 设置 OpenRouter 密钥并重启 Campus Care。',
    error: '这次请求没有完成，请重试。', recordingError: '无法访问麦克风，可以改为上传音频文件。',
    audioError: '无法读取录音，请试试 45 秒内的 WAV 或 M4A。', photoError: '请选择 2 MB 以内的 JPEG、PNG 或 WebP。',
    audioBalance: '录音或音频文件转写需要 OpenRouter 有至少 0.50 美元可用余额。你仍然可以打字提问。',
    notesBusy: '正在整理就诊笔记…', notesEmpty: '还没有可整理的就诊信息。可以先描述你想跟医生说的情况。',
    notesReady: '请核对内容，需要时可直接编辑。', notesStale: '收到新消息，可重新整理笔记。',
    concern: '主要困扰', duration: '持续时间', symptoms: '自述症状', changes: '变化', impact: '对日常生活的影响', questions: '想问的问题',
  },
  'zh-Hant': {
    assistant: '校園健康助手', takeaway: '先說重點', nextStep: '你可以先做', followUp: '想確認一件事',
    visitAction: '把這段對話整理成就診筆記', idle: '隨時可以提問', recordingNow: '正在錄音',
    language: '語言', reset: '新對話', title: '今天想了解甚麼？', intro: '查健康資訊、找校園醫療服務，或準備就診。',
    clinic: '預約校醫', clinicQuestion: '學校的校醫一般怎樣預約？', example: '了解普通感冒', exampleQuestion: '普通感冒是怎樣傳播的？',
    question: '你的問題', placeholder: '輸入健康問題，或貼上圖片…', remove: '移除', record: '錄音', stop: '結束錄音',
    audio: '音訊檔案', photo: '照片', search: '網上搜尋', auto: '搜尋 · 自動', online: '搜尋 · 開啟', offline: '搜尋 · 關閉', send: '發送',
    privacy: '提供健康資訊和就診準備。文字及所選媒體將傳送給模型服務。',
    notes: '就診筆記', 'notes-intro': '將你提供的資訊整理成可編輯的筆記，方便就診時使用。', prepare: '整理就診筆記',
    copy: '複製筆記', copied: '已複製', thinking: '正在準備回覆…', searching: '正在搜尋官方資料…',
    transcribing: 'Qwen 正在轉寫…', listening: '正在錄音，最長 45 秒。結束後由 Qwen 轉寫。',
    transcriptReady: '核對辨識結果，確認後再發送。', speechPreparing: '正在生成口語版…',
    speak: '朗讀', stopSpeech: '停止朗讀', spokenVersion: '口語版', speaking: '正在朗讀…',
    noVoice: '暫時無法播放聲音，可以查看下方口語版。', sources: '參考來源',
    webSource: '網上搜尋', localSource: '本地資料', officialSource: '官方入口', noWeb: '本次未取得可用的官方搜尋來源。',
    retry: '重試', readyError: '請在 .env 設定 OpenRouter 金鑰並重啟 Campus Care。',
    error: '這次請求未能完成，請重試。', recordingError: '無法存取麥克風，可以改為上載音訊檔案。',
    audioError: '無法讀取錄音，請試試 45 秒內的 WAV 或 M4A。', photoError: '請選擇小於 2 MB 的 JPEG、PNG 或 WebP。',
    audioBalance: '錄音或音訊檔案轉寫需要 OpenRouter 有至少 0.50 美元可用餘額。你仍然可以打字提問。',
    notesBusy: '正在整理就診筆記…', notesEmpty: '還沒有可整理的就診資料。可以先描述你想跟醫生說的情況。',
    notesReady: '請核對內容，有需要可直接編輯。', notesStale: '收到新訊息，可重新整理筆記。',
    concern: '主要困擾', duration: '持續時間', symptoms: '自述症狀', changes: '變化', impact: '對日常生活的影響', questions: '想問的問題',
  },
};
Object.assign(copy.en, {
  home: 'Home', homeTitle: 'A little space for you.', homeIntro: 'For the way you feel. Body and mind.',
  physicalIntro: "Something doesn't feel right? Let's understand it together.", physicalEnter: 'Talk about your body ↗',
  mentalIntro: 'A thought, a feeling, a difficult day. Start anywhere.', mentalEnter: 'Make room for your mind ↗',
  mentalTitle: "What's on your mind?", mentalWelcome: 'Take your time. A few words are enough to begin.',
  mentalPlaceholder: 'Say it your way…', mentalPrivacy: 'Through OpenRouter, recordings go to Qwen for transcription; messages go to Gemini. Review the transcript before sending. Leaving or resetting clears this tab’s conversation.',
  yourPace: 'AT YOUR PACE', mentalPanelTitle: 'Start wherever you are.',
  mentalPanelIntro: 'You can ask for ideas, or simply ask me to listen.',
  mentalBoundary: 'AI emotional support. Reach out to a professional for clinical care.',
  humanSupport: 'Find human support ↗', listenLabel: 'Just listen', overwhelmedLabel: 'Feeling overwhelmed',
  stepLabel: 'Find a small next step', listenStarter: "I'd like to talk. Please listen for now, without giving advice.",
  overwhelmedStarter: "I've been feeling overwhelmed and don't quite know where to start.",
  stepStarter: "I'd like some help finding one small step I can take today.",
});
Object.assign(copy['zh-Hans'], {
  home: '首页', homeTitle: '给自己，留一点空间。', homeIntro: '照顾身体，也安放心情。',
  physicalIntro: '身体有些不舒服？我们一起慢慢了解。', physicalEnter: '聊聊身体的感受 ↗',
  mentalIntro: '一些心事，一种情绪。想从哪里说都可以。', mentalEnter: '给心情一点空间 ↗',
  mentalTitle: '最近，心里装着什么？', mentalWelcome: '不着急，几句话也可以开始。',
  mentalPlaceholder: '按你自己的方式说…', mentalPrivacy: '经 OpenRouter，录音由 Qwen 转写，消息交给 Gemini。转写后可修改再发送。退出或重置会清空此页对话。',
  yourPace: '按你的节奏', mentalPanelTitle: '从此刻的你开始。', mentalPanelIntro: '可以一起想办法，也可以只让我听你说。',
  mentalBoundary: 'AI 提供日常情绪支持。专业诊疗请向专业人士求助。', humanSupport: '寻找真人支持 ↗',
  listenLabel: '只想说一说', overwhelmedLabel: '最近有点累', stepLabel: '找一个小小的下一步',
  listenStarter: '我想说说心事，先听我说就好，暂时不需要建议。', overwhelmedStarter: '最近有点应付不过来，也不知道从哪里说起。',
  stepStarter: '我想一起想一个今天能做到的小步骤。',
});
Object.assign(copy['zh-Hant'], {
  home: '首頁', homeTitle: '給自己，留一點空間。', homeIntro: '照顧身體，也安放心情。',
  physicalIntro: '身體有些不舒服？我們一起慢慢了解。', physicalEnter: '聊聊身體的感受 ↗',
  mentalIntro: '一些心事，一種情緒。想從哪裡說都可以。', mentalEnter: '給心情一點空間 ↗',
  mentalTitle: '最近，心裡裝著甚麼？', mentalWelcome: '不着急，幾句話也可以開始。',
  mentalPlaceholder: '按你自己的方式說…', mentalPrivacy: '經 OpenRouter，錄音由 Qwen 轉寫，訊息交給 Gemini。轉寫後可修改再傳送。離開或重設會清空此頁對話。',
  yourPace: '按你的節奏', mentalPanelTitle: '從此刻的你開始。', mentalPanelIntro: '可以一起想辦法，也可以只讓我聽你說。',
  mentalBoundary: 'AI 提供日常情緒支持。專業診療請向專業人士求助。', humanSupport: '尋找真人支持 ↗',
  listenLabel: '只想說一說', overwhelmedLabel: '最近有點累', stepLabel: '找一個小小的下一步',
  listenStarter: '我想說說心事，先聽我說就好，暫時不需要建議。', overwhelmedStarter: '最近有點應付不過來，也不知道從哪裡說起。',
  stepStarter: '我想一起想一個今天能做到的小步驟。',
});
const language = () => $('language').value;
const t = (key, lang = language()) => copy[lang][key] || copy.en[key];
const el = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
const turns = [];
const requests = new Set();
let quickReplies = null;
let chatMode = 'physical';
let configured = false;
let revision = 0;
let image = null;
let pending = false;
let photoPending = false;
let audioPending = false;
let notesPending = false;
let recorder = null;
let timer = null;
let speaking = null;
let preparing = false;
let preparingRecording = false;
let smileTimer = null;

function localize() {
  document.documentElement.lang = language();
  document.querySelectorAll('[data-t]').forEach(node => { node.textContent = t(node.dataset.t); });
  const mental = chatMode === 'mental';
  $('question').placeholder = t(mental ? 'mentalPlaceholder' : 'placeholder');
  $('welcome-title').textContent = t(mental ? 'mentalTitle' : 'title');
  document.querySelector('#welcome > p:not(.eyebrow)').textContent = t(mental ? 'mentalWelcome' : 'intro');
  document.querySelector('.conversation footer').textContent = t(mental ? 'mentalPrivacy' : 'privacy');
  $('companion-title').textContent = 'Campus Care';
  $('mic-label').textContent = t(recorder ? 'stop' : 'record');
  try { localStorage.setItem('campuscare-language', language()); } catch (_) {}
}

function setNotice(key, error = false) {
  $('notice').textContent = key ? t(key) : '';
  $('notice').classList.toggle('error', error);
}

function refresh() {
  $('send').disabled = !configured || pending || audioPending || !!recorder || preparingRecording || photoPending;
  $('mic').disabled = !configured || pending || audioPending || preparingRecording;
  $('audio').disabled = !configured || pending || audioPending || !!recorder || preparingRecording;
  $('photo').disabled = !configured || pending || photoPending;
  $('question').readOnly = pending;
  if (quickReplies) quickReplies.disabled = pending || audioPending || !!recorder || preparingRecording;
  $('make-notes').disabled = !configured || !turns.length || notesPending || pending;
  $('mic').setAttribute('aria-pressed', String(!!recorder));
  $('mic-label').textContent = t(recorder ? 'stop' : 'record');
  const playing = speaking?.playing;
  const speechPending = preparing || (speaking && !playing);
  const state = recorder ? 'listening' : playing ? 'speaking' :
    pending || audioPending || notesPending || speechPending ? 'thinking' : 'idle';
  document.body.dataset.state = state;
  $('progress').hidden = state === 'idle';
  const key = recorder ? 'listening' : playing ? 'speaking' : audioPending ? 'transcribing' :
    speechPending ? 'speechPreparing' : pending ? (chatMode === 'physical' && $('search').value === 'on' ? 'searching' : 'thinking') : 'notesBusy';
  $('progress-text').textContent = t(key);
  $('companion-status').textContent = t(state === 'idle' ? 'idle' : recorder ? 'recordingNow' : key);
}

async function api(path, payload, timeout = 47000) {
  const controller = new AbortController();
  requests.add(controller);
  const cutoff = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload), signal: controller.signal});
    if (!response.ok) {
      const error = new Error('Request failed');
      error.status = response.status;
      throw error;
    }
    return await response.json();
  } finally {
    clearTimeout(cutoff);
    requests.delete(controller);
  }
}

function addSources(card, sources, lang) {
  if (!sources.length) return;
  const details = el('details', undefined, 'sources');
  details.open = sources.some(source => source.origin === 'web' || source.origin === 'official');
  details.append(el('summary', `${t('sources', lang)} · ${sources.length}`));
  const list = el('ul');
  for (const source of sources) {
    const row = el('li');
    const link = el('a', source.title);
    link.href = source.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    const origin = {web: 'webSource', local: 'localSource', official: 'officialSource'}[source.origin];
    row.append(link, el('span', ' · ' + t(origin, lang), 'source-origin'));
    if (source.excerpt && card.dataset.kind === 'fallback') {
      row.append(el('p', source.excerpt, 'excerpt'));
      if (source.attribution) row.append(el('small', source.attribution, 'source-origin'));
    }
    list.append(row);
  }
  details.append(list);
  card.append(details);
}

function clearSmile() {
  clearTimeout(smileTimer);
  document.querySelectorAll('.avatar').forEach(node => node.removeAttribute('data-smile'));
}

function smileAtReply() {
  clearSmile();
  document.querySelectorAll('.avatar').forEach(node => node.setAttribute('data-smile', ''));
  smileTimer = setTimeout(clearSmile, 1600);
}

function speechButtonState(button, state, lang) {
  const label = t(state === 'loading' ? 'speechPreparing' : state === 'playing' ? 'stopSpeech' : 'speak', lang);
  button.title = label;
  button.setAttribute('aria-label', label);
  button.setAttribute('aria-pressed', String(state === 'playing'));
  button.setAttribute('aria-busy', String(state === 'loading'));
  button.dataset.speech = state;
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  const path = document.createElementNS(svg.namespaceURI, 'path');
  path.setAttribute('d', state === 'loading' ? 'M12 3a9 9 0 1 1-9 9' :
    state === 'playing' ? 'M8 8h8v8H8z' :
      'M11 5 6 9H3v6h3l5 4V5ZM15 8a6 6 0 0 1 0 8M18 5a10 10 0 0 1 0 14');
  path.setAttribute('fill', state === 'playing' ? 'currentColor' : 'none');
  path.setAttribute('stroke', 'currentColor');
  path.setAttribute('stroke-width', '1.7');
  path.setAttribute('stroke-linecap', 'round');
  path.setAttribute('stroke-linejoin', 'round');
  svg.append(path);
  button.replaceChildren(svg);
}

function stopSpeech() {
  if (!speaking) return;
  const target = speaking;
  speaking = null;
  target.stop();
  speechButtonState(target.button, 'idle', target.lang);
  refresh();
}

function addReadAloud(card, reply, lang) {
  const row = el('div', undefined, 'actions');
  const button = el('button', undefined, 'quiet speech-button');
  button.type = 'button';
  speechButtonState(button, 'idle', lang);
  const preview = el('p', undefined, 'spoken');
  preview.hidden = true;
  const feedback = el('div', undefined, 'notice');
  feedback.setAttribute('role', 'status');
  row.append(button);
  if (reply.visit_notes) {
    const notes = el('button', t('visitAction', lang), 'visit-action');
    notes.type = 'button';
    notes.onclick = () => {
      document.querySelector('.notes').scrollIntoView({block: 'nearest'});
      if (!$('make-notes').disabled) $('make-notes').click();
    };
    row.append(notes);
  }
  card.append(row, preview, feedback);
  let spoken = '';
  let audio = null;
  let playbackRate = 1;
  button.onclick = async () => {
    if (speaking?.button === button) {
      stopSpeech();
      return;
    }
    if (preparing) return;
    const active = revision;
    stopSpeech();
    try {
      if (!spoken) {
        button.disabled = true;
        preparing = true;
        speechButtonState(button, 'loading', lang);
        refresh();
        const version = reply.kind === 'urgent' ? {text: reply.answer} :
          await api('/api/spoken', {answer: [reply.answer, reply.next_step, reply.follow_up].filter(Boolean).join('\n').slice(0, 3500), language: lang});
        spoken = version.text;
        audio = version.audio || null;
        playbackRate = version.playback_rate || 1;
      }
      if (active !== revision) return;
      preview.textContent = t('spokenVersion', lang) + ' · ' + spoken;
      preview.hidden = false;
      const begin = (player, stop) => {
        speaking = {player, stop, button, lang, playing: false};
        feedback.textContent = '';
        speechButtonState(button, 'playing', lang);
        refresh();
      };
      const setPlaying = (player, playing) => {
        if (speaking?.player !== player) return;
        speaking.playing = playing;
        refresh();
      };
      const finish = (player, failed) => {
        if (speaking?.player !== player) return;
        stopSpeech();
        if (failed) feedback.textContent = t('noVoice', lang);
      };
      if (audio) {
        const bytes = Uint8Array.from(atob(audio), c => c.charCodeAt(0));
        const url = URL.createObjectURL(new Blob([bytes], {type: 'audio/mpeg'}));
        const player = new Audio(url);
        player.playbackRate = playbackRate;
        begin(player, () => { player.pause(); URL.revokeObjectURL(url); });
        player.onplaying = () => setPlaying(player, true);
        player.onwaiting = player.onpause = () => setPlaying(player, false);
        player.onended = () => finish(player, false);
        player.onerror = () => {
          if (speaking?.player === player && player.currentTime > 0) finish(player, true);
        };
        try {
          await player.play();
          return;
        } catch (_) {
          if (active !== revision || speaking?.player !== player) return;
          finish(player, false);
        }
      }
      if (!('speechSynthesis' in window && 'SpeechSynthesisUtterance' in window)) {
        feedback.textContent = t('noVoice', lang);
        return;
      }
      const speech = new SpeechSynthesisUtterance(spoken);
      speech.lang = {'en': 'en', 'zh-Hans': 'zh-CN', 'zh-Hant': 'zh-HK'}[lang];
      speech.rate = 1.12;
      const voices = window.speechSynthesis.getVoices();
      const local = voices.filter(voice => voice.localService);
      const matching = local.filter(v => v.lang.toLowerCase().startsWith(speech.lang.slice(0, 2)));
      const exact = matching.filter(v => v.lang.toLowerCase() === speech.lang.toLowerCase());
      const choices = exact.length ? exact : matching;
      const voice = choices.find(v => /premium|enhanced|siri|natural/i.test(v.name)) || choices[0];
      if (voice) speech.voice = voice;
      else if (voices.length) {
        feedback.textContent = t('noVoice', lang);
        return;
      }
      begin(speech, () => window.speechSynthesis.cancel());
      speech.onstart = speech.onresume = () => setPlaying(speech, true);
      speech.onpause = () => setPlaying(speech, false);
      speech.onend = () => finish(speech, false);
      speech.onerror = () => finish(speech, true);
      window.speechSynthesis.speak(speech);
    } catch (_) {
      if (active === revision) {
        if (speaking?.button === button) stopSpeech();
        feedback.textContent = t('error', lang);
      }
    } finally {
      if (active === revision) {
        preparing = false;
        button.disabled = false;
        if (speaking?.button !== button) speechButtonState(button, 'idle', lang);
        refresh();
      }
    }
  };
}

function scrollChat() {
  $('chat').scrollTop = $('chat').scrollHeight;
}

function clearImage() {
  image = null;
  $('photo-file').value = '';
  $('attachment').hidden = true;
  $('preview').removeAttribute('src');
}

function turnHistory() {
  const recent = [];
  let total = 0;
  for (const turn of turns.slice(-8).reverse()) {
    if (total + turn.text.length > 10000) break;
    recent.unshift(turn);
    total += turn.text.length;
  }
  return recent;
}

$('composer').onsubmit = async event => {
  event.preventDefault();
  const question = $('question').value.trim();
  if ($('send').disabled || (!question && !image)) return;
  const active = revision;
  const lang = language();
  const recent = turnHistory();
  const payload = {question, mode: chatMode, image: image?.data, turns: recent.map(turn => turn.text),
    assistant_answers: recent.map(turn => turn.answer), assistant_questions: recent.map(turn => turn.followUp),
    language: lang, search: $('search').value};
  clearSmile();
  stopSpeech();
  setNotice('');
  pending = true;
  refresh();
  $('welcome').hidden = true;
  const user = el('article', undefined, 'message user');
  if (image) {
    const picture = el('img');
    picture.alt = image.name;
    picture.src = image.data;
    user.append(picture);
  }
  if (question) user.append(el('p', question));
  $('chat').append(user);
  scrollChat();
  try {
    const reply = await api('/api/ask', payload);
    if (active !== revision) return;
    if (quickReplies) quickReplies.disabled = true;
    quickReplies = null;
    const card = el('article', undefined, 'message assistant');
    card.dataset.kind = reply.kind;
    if (reply.next_step || (reply.follow_up && chatMode !== 'mental')) {
      const sections = [
        ['takeaway', reply.answer], ['nextStep', reply.next_step], ['followUp', reply.follow_up],
      ];
      for (const [title, content] of sections) {
        if (!content) continue;
        const block = el('section', undefined, 'reply-section');
        block.dataset.section = title;
        block.append(el('h3', t(title, lang)), el('p', content));
        if (title === 'followUp' && reply.follow_up_options?.length) {
          quickReplies = el('fieldset', undefined, 'quick-replies');
          quickReplies.setAttribute('aria-label', t('followUp', lang));
          for (const choice of reply.follow_up_options) {
            const button = el('button', choice, 'chip');
            button.type = 'button';
            button.onclick = () => {
              const input = $('question');
              const draft = input.value.trim();
              const previousChoice = quickReplies.querySelector('[aria-pressed="true"]');
              const priorText = previousChoice?.textContent;
              const lines = draft.split('\n');
              if (priorText && lines.at(-1) === priorText) lines.pop();
              const value = [...lines.filter(Boolean), choice].join('\n');
              if (value.length > input.maxLength) return;
              input.value = value;
              previousChoice?.setAttribute('aria-pressed', 'false');
              button.setAttribute('aria-pressed', 'true');
              input.focus();
            };
            button.setAttribute('aria-pressed', 'false');
            quickReplies.append(button);
          }
          block.append(quickReplies);
        }
        card.append(block);
      }
    } else {
      card.append(el('p', reply.answer));
    }
    if (chatMode === 'mental' && reply.follow_up) {
      card.append(el('p', reply.follow_up, 'mental-question'));
    }
    if (reply.notice === 'no_web_source') card.append(el('p', t('noWeb', lang), 'notice'));
    addSources(card, reply.sources, lang);
    if (reply.kind !== 'fallback') addReadAloud(card, reply, lang);
    $('chat').append(card);
    if (reply.kind === 'conversation' || reply.kind === 'information') smileAtReply();
    if (question) {
      const answer = [reply.answer, reply.next_step].filter(Boolean).join('\n').slice(0, 1500);
      turns.push({text: question, answer, followUp: reply.follow_up || ''});
      if (turns.length > 8) turns.shift();
      if ($('facts').childElementCount) $('notes-state').textContent = t('notesStale');
    }
    $('question').value = '';
    clearImage();
  } catch (_) {
    if (active !== revision) return;
    user.remove();
    setNotice('error', true);
  } finally {
    if (active === revision) {
      pending = false;
      refresh();
      scrollChat();
    }
  }
};

function fileData(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function wav(samples) {
  const bytes = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(bytes);
  const tag = (index, word) => Array.from(word).forEach((c, i) => view.setUint8(index + i, c.charCodeAt(0)));
  tag(0, 'RIFF'); view.setUint32(4, bytes.byteLength - 8, true);
  tag(8, 'WAVE'); tag(12, 'fmt '); view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, 16000, true); view.setUint32(28, 32000, true);
  view.setUint16(32, 2, true); view.setUint16(34, 16, true);
  tag(36, 'data'); view.setUint32(40, samples.length * 2, true);
  samples.forEach((sample, i) => view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, sample)) * 32767, true));
  return new Blob([bytes], {type: 'audio/wav'});
}

async function encodeAudio(file) {
  if (!file.size || file.size > 12_000_000) throw new Error('Invalid audio size');
  const context = new AudioContext();
  try {
    const decoded = await context.decodeAudioData(await file.arrayBuffer());
    if (decoded.duration < .1 || decoded.duration > 45.2) throw new Error('Invalid duration');
    const frames = Math.min(720000, Math.floor(decoded.duration * 16000));
    const downmix = new OfflineAudioContext(1, frames, 16000);
    const track = downmix.createBufferSource();
    track.buffer = decoded;
    track.connect(downmix.destination);
    track.start();
    const mono = await downmix.startRendering();
    return (await fileData(wav(mono.getChannelData(0)))).split(',')[1];
  } finally {
    await context.close();
  }
}

async function transcribe(file, active) {
  if (active !== revision) return;
  audioPending = true;
  setNotice('');
  refresh();
  try {
    const audio = await encodeAudio(file);
    if (active !== revision) return;
    const {text} = await api('/api/transcribe', {audio});
    if (active !== revision) return;
    const input = $('question');
    input.value = [input.value.trim(), text].filter(Boolean).join('\n').slice(0, input.maxLength);
    setNotice('transcriptReady');
    input.focus();
  } catch (error) {
    if (active === revision) {
      setNotice(error.status === 402 ? 'audioBalance' : error.status ? 'error' : 'audioError', true);
    }
  } finally {
    if (active === revision) {
      audioPending = false;
      refresh();
    }
  }
}

$('mic').onclick = async () => {
  if (recorder) {
    if (recorder.state === 'recording') recorder.stop();
    return;
  }
  const active = revision;
  let stream;
  stopSpeech();
  preparingRecording = true;
  refresh();
  try {
    stream = await navigator.mediaDevices.getUserMedia({audio: true});
    if (active !== revision) {
      stream.getTracks().forEach(track => track.stop());
      return;
    }
    const recording = new MediaRecorder(stream);
    const chunks = [];
    recording.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    recording.onstop = () => {
      stream.getTracks().forEach(track => track.stop());
      if (active !== revision) return;
      clearTimeout(timer);
      recorder = null;
      transcribe(new Blob(chunks, {type: recording.mimeType}), active);
    };
    recording.onerror = () => {
      stream.getTracks().forEach(track => track.stop());
      if (active !== revision) return;
      clearTimeout(timer);
      recorder = null;
      setNotice('recordingError', true);
      refresh();
    };
    recording.start();
    recorder = recording;
    timer = setTimeout(() => { if (recording.state === 'recording') recording.stop(); }, 44800);
    setNotice('');
  } catch (_) {
    stream?.getTracks().forEach(track => track.stop());
    if (active === revision) setNotice('recordingError', true);
  } finally {
    if (active === revision) {
      preparingRecording = false;
      refresh();
    }
  }
};

$('audio').onclick = () => $('audio-file').click();
$('audio-file').onchange = event => {
  const file = event.target.files[0];
  if (file) transcribe(file, revision);
  event.target.value = '';
};
$('photo').onclick = () => $('photo-file').click();
async function attachImage(file) {
  if (!file || chatMode !== 'physical' || document.body.dataset.view !== 'chat' || pending || photoPending) return;
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 2_000_000) {
    clearImage();
    setNotice('photoError', true);
    return;
  }
  const active = revision;
  photoPending = true;
  refresh();
  try {
    const data = await fileData(file);
    if (active !== revision) return;
    image = {data, name: file.name || 'image.' + file.type.split('/')[1]};
    $('preview').src = image.data;
    $('file-name').textContent = image.name;
    $('attachment').hidden = false;
    setNotice('');
  } catch (_) {
    if (active === revision) setNotice('photoError', true);
  } finally {
    if (active === revision) {
      photoPending = false;
      refresh();
    }
  }
}
$('photo-file').onchange = event => {
  const file = event.target.files[0];
  event.target.value = '';
  attachImage(file);
};
$('composer').addEventListener('paste', event => {
  if (chatMode !== 'physical' || pending || photoPending) return;
  const item = Array.from(event.clipboardData?.items || []).find(item => item.type.startsWith('image/'));
  const file = item?.getAsFile();
  if (!file) return;
  event.preventDefault();
  attachImage(file);
});
$('remove-image').onclick = clearImage;

$('make-notes').onclick = async () => {
  const active = revision;
  const lang = language();
  const history = turnHistory().map(turn => turn.text);
  const list = $('facts');
  notesPending = true;
  $('notes-state').textContent = t('notesBusy', lang);
  refresh();
  try {
    const data = await api('/api/summary', {turns: history, language: lang});
    if (active !== revision) return;
    list.replaceChildren();
    for (const fact of data.facts) {
      const label = el('label', t(fact.field, lang));
      const editor = el('textarea');
      editor.id = 'fact-' + fact.field;
      editor.rows = 1;
      editor.value = fact.text;
      label.htmlFor = editor.id;
      editor.dataset.label = label.textContent;
      const field = el('div', undefined, 'note-field');
      field.dataset.field = fact.field;
      field.append(label, editor);
      list.append(field);
    }
    $('copy-notes').hidden = !data.facts.length;
    const stale = JSON.stringify(history) !== JSON.stringify(turnHistory().map(turn => turn.text));
    $('notes-state').textContent = t(stale ? 'notesStale' : data.facts.length ? 'notesReady' : 'notesEmpty', lang);
  } catch (_) {
    if (active === revision) $('notes-state').textContent = t('error', lang);
  } finally {
    if (active === revision) {
      notesPending = false;
      refresh();
    }
  }
};

$('copy-notes').onclick = async () => {
  const active = revision;
  const entries = Array.from($('facts').querySelectorAll('textarea'))
    .filter(node => node.value.trim())
    .map(node => node.dataset.label + '\n' + node.value.trim());
  if (!entries.length) return;
  try {
    await navigator.clipboard.writeText([$('notes-title').textContent, ...entries].join('\n\n'));
    if (active === revision) $('notes-state').textContent = t('copied');
  } catch (_) {
    if (active === revision) $('notes-state').textContent = t('error');
  }
};

$('reset').onclick = () => {
  revision++;
  clearSmile();
  requests.forEach(controller => controller.abort());
  stopSpeech();
  clearTimeout(timer);
  if (recorder?.state === 'recording') recorder.stop();
  recorder?.stream.getTracks().forEach(track => track.stop());
  recorder = null;
  pending = photoPending = audioPending = notesPending = preparing = preparingRecording = false;
  turns.length = 0;
  quickReplies = null;
  $('chat').replaceChildren();
  $('facts').replaceChildren();
  $('notes-state').textContent = '';
  $('copy-notes').hidden = true;
  $('welcome').hidden = false;
  $('question').value = '';
  clearImage();
  setNotice(configured ? '' : 'readyError', !configured);
  refresh();
  if (document.body.dataset.view === 'chat') $('question').focus();
};

function setView(mode) {
  $('reset').click();
  chatMode = mode || 'physical';
  const home = !mode;
  const mental = mode === 'mental';
  document.body.dataset.view = home ? 'home' : 'chat';
  document.body.dataset.mode = chatMode;
  $('landing').hidden = !home;
  $('workspace').hidden = home;
  $('reset').hidden = home;
  $('back-home').hidden = home;
  $('mode-label').textContent = chatMode.toUpperCase();
  document.querySelector('.notes').hidden = mental;
  $('mental-panel').hidden = !mental;
  document.querySelector('.suggestions').hidden = mental;
  for (const id of ['photo', 'search']) $(id).hidden = mental;
  localize();
  refresh();
  if (!home) $('question').focus();
}
$('physical-mode').onclick = () => setView('physical');
$('mental-mode').onclick = () => setView('mental');
$('back-home').onclick = () => setView(null);
$('home-link').onclick = event => { event.preventDefault(); setView(null); };
document.querySelectorAll('[data-starter]').forEach(button => {
  button.onclick = () => { $('question').value = t(button.dataset.starter); $('question').focus(); };
});
let gazeFrame = null;
document.addEventListener('pointermove', event => {
  if (gazeFrame || event.pointerType === 'touch') return;
  const x = event.clientX, y = event.clientY;
  gazeFrame = requestAnimationFrame(() => {
    for (const avatar of document.querySelectorAll('.avatar')) {
      const rect = avatar.getBoundingClientRect();
      if (!rect.width) continue;
      avatar.style.setProperty('--gaze-x', Math.max(-9, Math.min(9, (x - rect.x - rect.width / 2) / 45)) + 'px');
      avatar.style.setProperty('--gaze-y', Math.max(-6, Math.min(6, (y - rect.y - rect.height / 2) / 55)) + 'px');
    }
    gazeFrame = null;
  });
});
document.addEventListener('pointerout', event => {
  if (event.relatedTarget) return;
  document.querySelectorAll('.avatar').forEach(node => {
    node.style.setProperty('--gaze-x', '0px');
    node.style.setProperty('--gaze-y', '0px');
  });
});
$('language').onchange = () => { localize(); refresh(); };
$('search').onchange = refresh;
$('clinic').onclick = () => { $('question').value = t('clinicQuestion'); $('search').value = 'on'; $('question').focus(); };
$('example').onclick = () => { $('question').value = t('exampleQuestion'); $('question').focus(); };
$('question').onkeydown = event => {
  if (event.key !== 'Enter' || event.shiftKey || event.isComposing || event.keyCode === 229) return;
  event.preventDefault();
  if (!event.repeat) $('composer').requestSubmit();
};
try {
  const saved = localStorage.getItem('campuscare-language');
  if (Object.hasOwn(copy, saved)) $('language').value = saved;
} catch (_) {}
localize();
refresh();
fetch('/api/status').then(response => {
  if (!response.ok) throw new Error('Status unavailable');
  return response.json();
}).then(status => {
  configured = status.configured;
  if (!configured) setNotice('readyError', true);
  refresh();
}).catch(() => setNotice('error', true));
