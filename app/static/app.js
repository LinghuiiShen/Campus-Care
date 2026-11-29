'use strict';
const copy = {
  'zh-Hans': {
    brandSubtitle:'校园健康资料助手',eyebrow:'健康知识，有据可查',title:'从一个问题开始。\n让每条依据看得见。',
    intro:'了解校园常见健康问题，用中文或英文提问，并查看回答所依据的原文。',connecting:'正在连接本地服务…',
    try:'可以这样问',questionLabel:'输入健康知识问题',answerLanguage:'回答语言',auto:'跟随提问',sourceLanguage:'资料语言',allSources:'中英全部',englishSources:'英文原文',chineseSources:'中文原文',send:'提问',
    scope:'当前每次问题独立处理；多轮就诊摘要将在后续加入。',clear:'清空记录',boundary:'提供健康信息与资料核对，不提供个人诊断或处方。请勿输入姓名、学号或联系方式。',
    evidenceEyebrow:'回到资料本身',evidenceTitle:'原文与来源',emptyTitle:'先提一个问题',emptyDescription:'相关资料会显示在这里。展开卡片，即可核对原文、日期和适用地区。',
    collectionTitle:'这一版的资料范围',collectionText:'呼吸道健康与卫生知识，以及扭伤、膝背痛、腹泻呕吐、头痛、经期疼痛、皮肤瘙痒、虫咬和擦伤的部分资料。覆盖范围有限，不提供诊断。',collectionLanguage:'目前官方中文原文主要覆盖洁手与口罩；其他主题可检索英文资料。译文与生成解释不代表机构原文或认可。',footer:'课程原型 · 当前会话不会保存到服务器',
    placeholder:'例如：普通感冒和流感有什么区别？',offline:'本地资料检索',model:'模型回答已启用',snapshot:'资料批次',offlineDescription:'无需模型即可检索原文、补充情况和查看已审核的资料支持；模型解释需要连接模型服务。',modelDescription:'模型会收到当前问题及相关资料，并按所选语言生成解释。请勿输入可识别个人身份的信息。',
    stats:s=>`${s.documents} 份文档 · ${s.passages} 个一般问答片段`,pending:'正在查找相关资料…',assistant:'资料助手',source:'来源',references:'进一步查询入口',referenceNote:'以下是参考链接，不是本次检索到的原文片段或实时数据。',viewOriginal:'打开官方原文 ↗',updated:'更新或审阅',accessed:'资料复制日期',region:'适用地区',copyAnswer:'复制回答',copied:'已复制',copyFailed:'复制失败，请手动选择文字',showSources:'查看本条来源',generated:'模型生成解释',extractive:'原文检索',rule:'规则提示',error:'服务暂不可用，请检查本地服务后重试。',
    examples:['普通感冒和流感有什么区别？','扭伤脚踝后，冰敷要注意什么？','我腿有点痛，应该怎么办？'],
  },
  en: {
    brandSubtitle:'Health information for students',eyebrow:'HEALTH INFORMATION, WITH EVIDENCE',title:'Start with a question.\nSee the evidence behind it.',
    intro:'Explore campus health questions in English or Chinese, with original sources available to inspect.',connecting:'Connecting to the local service…',
    try:'A few starting points',questionLabel:'Ask a health-information question',answerLanguage:'Answer language',auto:'Match question',sourceLanguage:'Source language',allSources:'English + Chinese',englishSources:'English originals',chineseSources:'Chinese originals',send:'Ask',
    scope:'Each question is independent. Visit summaries and history tracking come later.',clear:'Clear session',boundary:'Health information and source checking, without personal diagnosis or prescriptions. Do not enter names, student IDs or contact details.',
    evidenceEyebrow:'BACK TO THE ORIGINAL',evidenceTitle:'Evidence & sources',emptyTitle:'Ask your first question',emptyDescription:'Relevant sources appear here. Expand a card to inspect the original text, date and region.',
    collectionTitle:'What this version covers',collectionText:'Respiratory health and hygiene, plus selected injury, knee/back pain, diarrhoea/vomiting, headache, period-pain, itchy-skin, insect-bite and small-wound information. Coverage is limited; this service does not diagnose.',collectionLanguage:'Official Chinese originals currently cover hand hygiene and masks. Other topics use English sources. Generated explanations and translations are separate from institution-authored text.',footer:'Course prototype · The server does not save your conversation',
    placeholder:'For example: How is a common cold different from flu?',offline:'Local evidence retrieval',model:'Model answers enabled',snapshot:'Source snapshot',offlineDescription:'Without a model, you can inspect sources, clarify details and view reviewed source-based support. Model-generated explanations require a model connection.',modelDescription:'Your current question and selected passages will be sent to the configured model service. Do not include identifying personal information.',
    stats:s=>`${s.documents} documents · ${s.passages} general-Q&A passages`,pending:'Finding relevant sources…',assistant:'INFORMATION ASSISTANT',source:'Source',references:'Further reference links',referenceNote:'These are reference entry points, not retrieved passages or live statistics.',viewOriginal:'Open official original ↗',updated:'Updated / reviewed',accessed:'Copied on',region:'Source region',copyAnswer:'Copy answer',copied:'Copied',copyFailed:'Copy failed; select the text manually',showSources:'Show these sources',generated:'Generated explanation',extractive:'Original passages',rule:'Rule-based notice',error:'The service is unavailable. Check the local server and try again.',
    examples:['How is a common cold different from flu?','How should I use an ice pack for an ankle sprain?','My leg hurts. What should I do?'],
  }
};
copy['zh-Hant'] = {
  brandSubtitle:'校園健康資料助手',eyebrow:'健康知識，有據可查',title:'從一個問題開始。\n讓每條依據看得見。',
  intro:'了解校園常見健康問題，用中文或英文提問，並查看回答所依據的原文。',connecting:'正在連接本地服務…',
  try:'可以這樣問',questionLabel:'輸入健康知識問題',answerLanguage:'回答語言',auto:'跟隨提問',sourceLanguage:'資料語言',allSources:'中英全部',englishSources:'英文原文',chineseSources:'中文原文',send:'提問',
  scope:'目前每次問題獨立處理；多輪就診摘要將在後續加入。',clear:'清空記錄',boundary:'提供健康資訊與資料核對，不提供個人診斷或處方。請勿輸入姓名、學號或聯絡資料。',
  evidenceEyebrow:'回到資料本身',evidenceTitle:'原文與來源',emptyTitle:'先提一個問題',emptyDescription:'相關資料會顯示在這裡。展開卡片，即可核對原文、日期和適用地區。',
  collectionTitle:'這一版的資料範圍',collectionText:'呼吸道健康與衞生知識，以及扭傷、膝背痛、腹瀉嘔吐、頭痛、經期疼痛、皮膚搔癢、蟲咬和擦傷的部分資料。涵蓋範圍有限，不提供診斷。',collectionLanguage:'目前官方中文原文主要涵蓋潔手與口罩；其他主題可檢索英文資料。譯文與生成解釋不代表機構原文或認可。',footer:'課程原型 · 目前對話不會儲存至伺服器',
  placeholder:'例如：普通傷風和流感有甚麼分別？',offline:'本地資料檢索',model:'模型回答已啟用',snapshot:'資料批次',offlineDescription:'無需模型即可檢索原文、補充情況和查看已審核的資料支持；模型解釋需要連接模型服務。',modelDescription:'模型會收到目前問題及相關資料，並按所選語言生成解釋。請勿輸入可識別個人身分的資料。',
  stats:s=>`${s.documents} 份文件 · ${s.passages} 個一般問答片段`,pending:'正在尋找相關資料…',assistant:'資料助手',source:'來源',references:'進一步查詢入口',referenceNote:'以下是參考連結，不是本次檢索到的原文片段或即時數據。',viewOriginal:'開啟官方原文 ↗',updated:'更新或審閱',accessed:'資料複製日期',region:'適用地區',copyAnswer:'複製回答',copied:'已複製',copyFailed:'複製失敗，請手動選取文字',showSources:'查看本則來源',generated:'模型生成解釋',extractive:'原文檢索',rule:'規則提示',error:'服務暫不可用，請檢查本地服務後重試。',
  examples:['普通傷風和流感有甚麼分別？','扭傷腳踝後，冰敷要注意甚麼？','我腿有點痛，應該怎樣處理？'],
};
Object.assign(copy['zh-Hans'],{clarify:'补充信息',careNotice:'就医提示'});
Object.assign(copy['zh-Hant'],{clarify:'補充資料',careNotice:'就醫提示'});
Object.assign(copy.en,{clarify:'More detail needed',careNotice:'Care-seeking notice'});
Object.assign(copy['zh-Hans'],{scope:'补充回答会接着这次不适；开始新问题或清空记录可重置。',newTopic:'开始新问题',continuing:'当前问题：',reported:'你已提供的信息（可以更正）',unknown:'尚不清楚',declined:'选择不回答',unresolved:'待确认',support:'资料支持',limited:'已停止追问；没有提供的信息仍为未知。',contextEnded:'本轮上下文已结束。下次提问可重新描述情况。',modelDescription:'当前问题、本次不适的补充信息及相关资料会发送给配置的模型服务。请勿输入身份信息。'});
Object.assign(copy['zh-Hant'],{scope:'補充回答會接著這次不適；開始新問題或清空記錄可重置。',newTopic:'開始新問題',continuing:'目前問題：',reported:'你已提供的資料（可以更正）',unknown:'尚不清楚',declined:'選擇不回答',unresolved:'待確認',support:'資料支持',limited:'已停止追問；沒有提供的資料仍為未知。',contextEnded:'本輪上下文已結束。下次提問可重新描述情況。',modelDescription:'目前問題、本次不適的補充資料及相關原文會傳送給設定的模型服務。請勿輸入身分資料。'});
Object.assign(copy.en,{scope:'Replies continue this complaint. Start a new question or clear the session to reset.',newTopic:'New question',continuing:'Current question: ',reported:'What you have shared (you can correct it)',unknown:'Unknown',declined:'Prefer not to answer',unresolved:'Not confirmed',support:'Source-based support',limited:'Follow-up questions have stopped; missing details remain unknown.',contextEnded:'This context has ended. Describe the situation again for a new question.',modelDescription:'Your question, current-complaint details and selected passages go to the configured model service. Do not include identifying information.'});
Object.assign(copy['zh-Hans'],{visitSummary:'整理就诊信息',summaryHint:'先描述本次不适，即可整理摘要。',summaryReady:'仅整理当前记录，无需模型。',summaryBusy:'正在整理…',summaryTag:'用户自述整理',summaryCopy:'复制摘要',summarySource:'核对原话',summaryStale:'此后有新消息，请重新整理以核对最新情况。',summaryPast:'这是上一份记录的摘要，请勿作为当前情况使用。',summaryError:'摘要暂不可用，请重试。',summaryLimit:'摘要仅包含当前保留的记录。'});
Object.assign(copy['zh-Hant'],{visitSummary:'整理就診資料',summaryHint:'先描述本次不適，即可整理摘要。',summaryReady:'僅整理目前記錄，無需模型。',summaryBusy:'正在整理…',summaryTag:'使用者自述整理',summaryCopy:'複製摘要',summarySource:'核對原話',summaryStale:'此後有新訊息，請重新整理以核對最新情況。',summaryPast:'這是上一份記錄的摘要，請勿作為目前情況使用。',summaryError:'摘要暫不可用，請重試。',summaryLimit:'摘要僅包含目前保留的記錄。'});
Object.assign(copy.en,{visitSummary:'Visit summary',summaryHint:'Describe the current complaint to prepare a summary.',summaryReady:'Uses current records only; no model required.',summaryBusy:'Preparing…',summaryTag:'User-reported summary',summaryCopy:'Copy summary',summarySource:'Check original words',summaryStale:'New messages were added. Prepare a new summary to check the latest information.',summaryPast:'This summary belongs to an earlier episode; do not treat it as current.',summaryError:'Summary unavailable. Please try again.',summaryLimit:'Only currently retained messages are included.'});
Object.assign(copy['zh-Hans'],{brandSubtitle:'校园健康信息',title:'健康咨询',intro:'查阅健康资料，整理就诊前的信息。',placeholder:'补充情况，或输入健康知识问题…',send:'发送',evidenceTitle:'资料来源',summaryTab:'就诊摘要',sourceList:'本条回答的资料',emptyTitle:'当前没有引用资料',emptyDescription:'知识回答的原文与引用将显示在这里。补充信息时可能暂时没有引用。',collectionTitle:'当前资料范围',welcomeTitle:'描述你的情况，或查阅健康知识',welcomeText:'补充信息会保留在本次记录中，方便随后整理就诊摘要。',noComplaint:'健康知识咨询',recordClosed:'本次记录已结束',summaryEmptyTitle:'就诊前，把情况整理清楚',summaryRefresh:'整理当前记录',chatLabel:'咨询记录',panelLabel:'资料与摘要'});
Object.assign(copy['zh-Hant'],{brandSubtitle:'校園健康資訊',title:'健康諮詢',intro:'查閱健康資料，整理就診前的資訊。',placeholder:'補充情況，或輸入健康知識問題…',send:'傳送',evidenceTitle:'資料來源',summaryTab:'就診摘要',sourceList:'本則回答的資料',emptyTitle:'目前沒有引用資料',emptyDescription:'知識回答的原文與引用會顯示在這裡。補充資料時可能暫時沒有引用。',collectionTitle:'目前資料範圍',welcomeTitle:'描述你的情況，或查閱健康知識',welcomeText:'補充資料會保留在本次記錄中，方便隨後整理就診摘要。',noComplaint:'健康知識諮詢',recordClosed:'本次記錄已結束',summaryEmptyTitle:'就診前，把情況整理清楚',summaryRefresh:'整理目前記錄',chatLabel:'諮詢記錄',panelLabel:'資料與摘要'});
Object.assign(copy.en,{brandSubtitle:'Campus health information',title:'Health consultation',intro:'Explore health information and prepare for your visit.',placeholder:'Add details or ask a health-information question…',send:'Send',evidenceTitle:'Sources',summaryTab:'Visit summary',sourceList:'Sources for this answer',emptyTitle:'No sources selected',emptyDescription:'Original passages and citations appear here. Clarification may not include sources.',collectionTitle:'Current coverage',welcomeTitle:'Describe your situation or explore health information',welcomeText:'Details stay in this episode so you can prepare a visit summary.',noComplaint:'Health information',recordClosed:'This episode has ended',summaryEmptyTitle:'Prepare the details for your visit',summaryRefresh:'Prepare current summary',chatLabel:'Consultation messages',panelLabel:'Sources and summary'});
Object.assign(copy['zh-Hans'],{themeLabel:'界面外观',themeLight:'浅色',themeDark:'深色',themeSystem:'跟随系统'});
Object.assign(copy['zh-Hant'],{themeLabel:'介面外觀',themeLight:'淺色',themeDark:'深色',themeSystem:'跟隨系統'});
Object.assign(copy.en,{themeLabel:'Appearance',themeLight:'Light',themeDark:'Dark',themeSystem:'System'});

Object.assign(copy['zh-Hans'],{photoAdd:'添加照片',photoCamera:'拍照',photoAttached:'已附照片',photoRemove:'移除',photoObservations:'图片观察',photoBusy:'正在准备照片…',photoError:'无法读取照片，请选择 JPEG、PNG 或 WebP 图片（不超过 12 MB）。',photoReady:'照片只用于本次提问',photoDisabled:'当前服务未启用图片理解',photoDefault:'请结合这张照片提供相关健康信息。',photoPrivacyRemote:'发送后，照片会交给当前配置的模型服务处理。本应用不保存照片；请避开人脸和身份信息。',photoPrivacyLocal:'发送后，照片会交给本机模型处理。本应用不保存照片。',photoProgress:'正在查看照片并检索资料…'});
Object.assign(copy['zh-Hant'],{photoAdd:'添加照片',photoCamera:'拍照',photoAttached:'已附照片',photoRemove:'移除',photoObservations:'圖片觀察',photoBusy:'正在準備照片…',photoError:'無法讀取照片，請選擇 JPEG、PNG 或 WebP 圖片（不超過 12 MB）。',photoReady:'照片只用於本次提問',photoDisabled:'目前服務未啟用圖片理解',photoDefault:'請結合這張照片提供相關健康資訊。',photoPrivacyRemote:'傳送後，照片會交給目前設定的模型服務處理。本應用不儲存照片；請避開人臉和身分資料。',photoPrivacyLocal:'傳送後，照片會交給本機模型處理。本應用不儲存照片。',photoProgress:'正在查看照片並檢索資料…'});
Object.assign(copy.en,{photoAdd:'Add photo',photoCamera:'Take photo',photoAttached:'Photo attached',photoRemove:'Remove',photoObservations:'Photo observations',photoBusy:'Preparing photo…',photoError:'Cannot read this photo. Choose JPEG, PNG or WebP, up to 12 MB.',photoReady:'Used for this question only',photoDisabled:'Photo understanding is not enabled',photoDefault:'Please use this photo to help with relevant health information.',photoPrivacyRemote:'Sending shares this photo with the configured model service. This app does not save photos. Avoid faces and identifying details.',photoPrivacyLocal:'Sending shares this photo with the local model. This app does not save photos.',photoProgress:'Looking at the photo and finding sources…'});
Object.assign(copy['zh-Hans'],{conversationTab:'对话',settings:'设置',interfaceLanguage:'界面语言',panelLabel:'咨询导航',newTopic:'新问题',welcomeKicker:'CAMPUS CARE · 校园健康',welcomeTitle:'有什么健康问题想了解？',welcomeText:'描述你的情况，也可以附上一张照片。',placeholder:'输入你的健康问题…',composerCaption:'基于健康资料回答，引用来源可随时查看。',sourcesKicker:'参考与核对',sourcesIntro:'查看回答所依据的原文、日期与适用地区。',summaryKicker:'就诊准备',summaryIntro:'整理你提供的情况，就诊时方便说明和核对。',boundary:'健康信息参考，不替代诊断。请勿输入身份信息。',footer:'当前会话不会保存到服务器'});
Object.assign(copy['zh-Hant'],{conversationTab:'對話',settings:'設定',interfaceLanguage:'介面語言',panelLabel:'諮詢導覽',newTopic:'新問題',welcomeKicker:'CAMPUS CARE · 校園健康',welcomeTitle:'有甚麼健康問題想了解？',welcomeText:'描述你的情況，也可以附上一張照片。',placeholder:'輸入你的健康問題…',composerCaption:'根據健康資料回答，引用來源可隨時查看。',sourcesKicker:'參考與核對',sourcesIntro:'查看回答所依據的原文、日期與適用地區。',summaryKicker:'就診準備',summaryIntro:'整理你提供的情況，就診時方便說明和核對。',boundary:'健康資訊參考，不替代診斷。請勿輸入身分資料。',footer:'目前對話不會儲存至伺服器'});
Object.assign(copy.en,{conversationTab:'Conversation',settings:'Settings',interfaceLanguage:'Interface language',panelLabel:'Consultation navigation',newTopic:'New question',welcomeKicker:'CAMPUS CARE · STUDENT HEALTH',welcomeTitle:'What would you like to know?',welcomeText:'Describe your health concern. Add a photo if it helps.',placeholder:'Ask a health question…',composerCaption:'Answers grounded in health information, with sources to explore.',sourcesKicker:'REFERENCE & REVIEW',sourcesIntro:'Explore the original passages, dates and regions behind an answer.',summaryKicker:'PREPARE FOR YOUR VISIT',summaryIntro:'Organize the details you shared to discuss at your visit.',boundary:'Health information, not a diagnosis. Avoid identifying details.',footer:'Your conversation is not saved on the server'});
let photoDraft=null, photoEpoch=0, photoBusy=false;
function renderPhoto(){
  $('photo-preview').hidden=!photoDraft;
  $('photo-privacy').hidden=!photoDraft;
  $('photo-thumbnail').alt=t('photoAttached');
  if(photoDraft){$('photo-thumbnail').src=photoDraft.data;$('photo-filename').textContent=photoDraft.name;}
  else{$('photo-thumbnail').removeAttribute('src');$('photo-filename').textContent='';}
  $('photo-status').textContent=photoBusy?t('photoBusy'):photoDraft?t(status?.features?.photo_understanding?'photoReady':'photoDisabled'):'';
  $('photo-privacy').textContent=t(status?.model_location==='local'?'photoPrivacyLocal':'photoPrivacyRemote');
}
function clearPhoto(){photoEpoch++;photoDraft=null;photoBusy=false;$('photo-file').value='';$('photo-capture').value='';renderPhoto();}
async function selectPhoto(file){
  if(!file)return;
  const epoch=++photoEpoch;photoDraft=null;photoBusy=true;renderPhoto();
  try{
    if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>12_000_000)throw new Error('format');
    const bitmap=await createImageBitmap(file);
    try{
      if(epoch!==photoEpoch)return;
      const scale=Math.min(1,1600/Math.max(bitmap.width,bitmap.height));
      const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
      const ctx=canvas.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);
      // Normalize orientation and strip file metadata; no quality scoring.
      const data=canvas.toDataURL('image/jpeg',0.9);
      if(data.length>2_650_000)throw new Error('size');
      photoDraft={data,name:file.name};
    }finally{bitmap.close();}
  }catch{if(epoch===photoEpoch){photoBusy=false;renderPhoto();$('photo-status').textContent=t('photoError');return;}}
  if(epoch===photoEpoch){photoBusy=false;renderPhoto();}
}

let ui = 'en', status = null, pending = null, activeEvidence = {sources:[], references:[]}, complaint = null;
let summaryRecord = null, summaryPending = null, summaryEpoch = 0;
Object.assign(copy['zh-Hans'], {localModel:'本地模型回答',localModelDescription:'使用本机模型根据相关资料生成解释。首次提问需要加载模型，可能稍慢。',generating:'正在检索资料并生成回答…'});
Object.assign(copy['zh-Hant'], {localModel:'本地模型回答',localModelDescription:'使用本機模型根據相關資料生成解釋。首次提問需要載入模型，可能稍慢。',generating:'正在檢索資料並生成回答…'});
Object.assign(copy.en, {localModel:'Local model answers',localModelDescription:'A model on this computer generates explanations from the selected passages. The first question may take longer while the model loads.',generating:'Retrieving sources and generating an answer…'});
// Configuration is not a connection check. Each reply labels its actual route.
Object.assign(copy.en,{model:'Model configured',localModel:'Local model configured',
  modelDescription:'Availability has not been checked. Replies are labelled as generated answers, source passages or rule-based support.',
  localModelDescription:'Availability has not been checked. A local model is used only when a reply needs generation; other replies use sources or rules.',
  generating:'Processing your question…',clarify:'Clarification · rule-based',support:'Source-based support · rule-based',
  careNotice:'Care notice · rule-based',modelFallback:'Generation failed · original passages',evidenceGap:'Evidence insufficient',
  modelGap:'Model found insufficient evidence'});
Object.assign(copy['zh-Hans'],{model:'已配置模型',localModel:'已配置本地模型',
  modelDescription:'尚未检查模型是否可用。每条回复会注明是模型生成、资料原文还是规则引导。',
  localModelDescription:'尚未检查模型是否可用。需要生成时才调用本地模型；其他回复使用资料或规则引导。',
  generating:'正在处理你的问题…',clarify:'补充信息 · 规则引导',support:'资料支持 · 规则引导',
  careNotice:'就医提示 · 规则引导',modelFallback:'生成失败 · 展示原文',evidenceGap:'资料不足',modelGap:'模型判断资料不足'});
Object.assign(copy['zh-Hant'],{model:'已設定模型',localModel:'已設定本地模型',
  modelDescription:'尚未檢查模型是否可用。每則回覆會註明是模型產生、資料原文還是規則引導。',
  localModelDescription:'尚未檢查模型是否可用。需要產生回答時才呼叫本地模型；其他回覆使用資料或規則引導。',
  generating:'正在處理你的問題…',clarify:'補充資料 · 規則引導',support:'資料支持 · 規則引導',
  careNotice:'就醫提示 · 規則引導',modelFallback:'產生回答失敗 · 展示原文',evidenceGap:'資料不足',modelGap:'模型判斷資料不足'});
function answerLabel(response){
  if(response.generation_status==='failed')return 'modelFallback';
  if(response.route==='insufficient_evidence')return response.generation_status==='insufficient_evidence'?'modelGap':'evidenceGap';
  if(response.route==='clarification')return 'clarify';
  if(response.route==='guided_support')return 'support';
  if(['seek_care','urgent'].includes(response.route))return 'careNotice';
  return response.mode==='model'?'generated':response.mode==='rule'?'rule':'extractive';
}
const $ = id => document.getElementById(id);
const t = key => copy[ui][key];
// Only an appearance preference is persisted; conversations stay in memory.
const themeKey='campus-care-theme';
function applyTheme(value){
  const theme=['light','dark','system'].includes(value)?value:'light';
  document.documentElement.dataset.theme=theme;
  $('theme').value=theme;
}
let savedTheme='light';
try{savedTheme=localStorage.getItem(themeKey)||'light';}catch{}
applyTheme(savedTheme);
$('theme').onchange=event=>{applyTheme(event.target.value);try{localStorage.setItem(themeKey,event.target.value);}catch{}};
window.addEventListener('storage',event=>{if(event.key===themeKey)applyTheme(event.newValue);});
function node(tag, text, cls) { const el=document.createElement(tag); if(text!==undefined) el.textContent=text; if(cls) el.className=cls; return el; }
function safeLink(url, label) { const a=node('a',label); const target=new URL(url); if(!['https:','http:'].includes(target.protocol)) throw new Error('Invalid source URL'); a.href=target.href; a.target='_blank'; a.rel='noopener noreferrer'; return a; }
function applyLanguage(){
  document.documentElement.lang=ui;
  document.querySelectorAll('[data-i18n]').forEach(el=>{const value=t(el.dataset.i18n); if(typeof value==='string')el.textContent=value;});
  $('ui-language').value=ui;
  $('chat').setAttribute('aria-label',t('chatLabel'));
  document.querySelector('.panel-tabs').setAttribute('aria-label',t('panelLabel'));
  $('question').placeholder=t('placeholder');
  if(status){const local=status.mode==='model'&&status.model_location==='local';$('mode-label').textContent=t(status.mode==='model'?(local?'localModel':'model'):'offline')+(status.mode==='model'?` · ${status.model}`:'');$('mode-description').textContent=t(status.mode==='model'?(local?'localModelDescription':'modelDescription'):'offlineDescription');$('snapshot').textContent=`${t('snapshot')} ${status.snapshot_date}`;$('collection-stats').textContent=t('stats')(status);}
  const opened=[...document.querySelectorAll('.source-card[open]')].map(el=>el.id);
  renderSources(activeEvidence.sources,activeEvidence.references);
  opened.forEach(id=>{if($(id))$(id).open=true;});
  renderContext();
  renderSummaryControl();
  renderPhoto();
}
function renderContext(){
  $('context-label').textContent=complaint?.active?t('continuing')+complaint.topic_label:summaryRecord?t('recordClosed'):t('noComplaint');
}
const panels=['conversation','sources','summary'];
let panel='conversation';
let conversationScroll=0;
function selectPanel(name, reveal=false){
  if(panel==='conversation')conversationScroll=$('chat').scrollTop;
  panels.forEach(id=>{const active=id===name;$(id+'-tab').setAttribute('aria-selected',String(active));$(id+'-tab').tabIndex=active?0:-1;$(id+'-pane').hidden=!active;});
  panel=name;
  $('settings').open=false;
  if(name==='conversation')$('chat').scrollTop=conversationScroll;
  if(reveal)$(name+'-tab').focus();
}
panels.forEach((name,index)=>{
  const tab=$(name+'-tab');tab.onclick=()=>selectPanel(name);
  tab.onkeydown=event=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(event.key)){event.preventDefault();const next=event.key==='Home'?0:event.key==='End'?2:(index+(event.key==='ArrowRight'?1:2))%3;selectPanel(panels[next]);$(panels[next]+'-tab').focus();}};
});
document.addEventListener('click',event=>{if(!$('settings').contains(event.target))$('settings').open=false;});
$('settings').addEventListener('keydown',event=>{if(event.key==='Escape'){$('settings').open=false;$('settings').querySelector('summary').focus();}});
function markSummaries(key){$('summary-results').querySelectorAll('.summary-version').forEach(el=>{el.hidden=false;el.dataset.i18n=key;el.textContent=t(key);});}
function renderSummaryControl(){
  $('visit-summary').disabled=!summaryRecord||!!pending||!!summaryPending;
  $('summary-empty').hidden=!!$('summary-results').children.length;
  $('summary-status').textContent=t(summaryPending?'summaryBusy':summaryRecord?'summaryReady':'summaryHint');
}
function cancelSummary(){if(summaryPending)summaryPending.abort();summaryPending=null;summaryEpoch++;}
function resetContext(){cancelSummary();summaryRecord=null;complaint=null;markSummaries('summaryPast');renderContext();renderSummaryControl();}
function updateSummaryRecord(data){
  cancelSummary();
  if(data.follow_up){
    const f=data.follow_up;
    const prior=summaryRecord?.turns||[];
    const continues=prior.length&&f.turns.length>prior.length&&prior.every((v,i)=>f.turns[i]===v);
    markSummaries(continues?'summaryStale':'summaryPast');
    summaryRecord={turns:[...f.turns],question_history:f.question_history.map(ids=>[...ids]),reviewed_facts:f.reviewed_facts||[]};
  }else{summaryRecord=null;markSummaries('summaryPast');}
  renderSummaryControl();
}
function appendSummary(data){
  const block=node('article',undefined,'message visit-summary-card');block.lang=data.language;
  const heading=node('div',undefined,'summary-card-heading');heading.append(node('h2',data.title),node('span',t('summaryTag'),'route-tag'));block.append(heading);
  const stale=node('p','','summary-version notice');stale.hidden=true;block.append(stale,node('p',data.notice,'smallprint'));
  if(data.limit_notice)block.append(node('p',data.limit_notice,'notice'));
  block.append(node('h3',data.labels.facts));
  const list=node('dl',undefined,'summary-facts');
  const fieldOrder=['symptoms','location','side','duration','severity','fever','temperature'];
  const rank=id=>fieldOrder.includes(id)?fieldOrder.indexOf(id):fieldOrder.length;
  [...data.facts].sort((a,b)=>rank(a.id)-rank(b.id)).forEach(f=>{
    list.append(node('dt',f.label));const dd=node('dd');dd.append(node('p',f.text),node('span',f.status_label,'smallprint'));
    const detail=node('details');detail.append(node('summary',`${t('summarySource')} · ${f.source_label}`),node('blockquote',f.source_text));dd.append(detail);list.append(dd);
  });block.append(list);
  if(data.missing.length){block.append(node('h3',data.labels.missing));const ul=node('ul');data.missing.forEach(f=>ul.append(node('li',`${f.label}：${f.status_label}`)));block.append(ul);}
  const originals=node('details',undefined,'summary-originals');originals.append(node('summary',data.labels.originals));
  data.originals.forEach(f=>{originals.append(node('strong',f.label),node('blockquote',f.text));});block.append(originals);
  const tools=node('div',undefined,'message-tools');const button=node('button',t('summaryCopy'),'summary-button');button.type='button';
  button.onclick=async()=>{try{await navigator.clipboard.writeText((stale.hidden?'':stale.textContent+'\n\n')+data.copy_text);button.textContent=t('copied');}catch{button.textContent=t('copyFailed');}};
  tools.append(button);heading.append(tools);$('summary-results').prepend(block);selectPanel('summary',true);
}
$('visit-summary').onclick=async()=>{
  if(!summaryRecord||pending||summaryPending)return;
  const controller=new AbortController(),epoch=summaryEpoch;summaryPending=controller;renderSummaryControl();
  const language=$('answer-language').value==='auto'?ui:$('answer-language').value;
  try{
    const response=await fetch('/api/summary',{method:'POST',headers:{'Content-Type':'application/json'},signal:controller.signal,
      body:JSON.stringify({context:summaryRecord.turns,context_questions:summaryRecord.question_history,reviewed_facts:summaryRecord.reviewed_facts,language})});
    if(!response.ok)throw new Error('Summary request failed');const data=await response.json();
    if(controller.signal.aborted||epoch!==summaryEpoch||summaryPending!==controller)return;
    appendSummary(data);
  }catch(error){if(error.name!=='AbortError'&&epoch===summaryEpoch){$('summary-results').prepend(node('p',t('summaryError'),'error-message'));selectPanel('summary',true);}}
  finally{if(summaryPending===controller){summaryPending=null;renderSummaryControl();}}
};
function renderSources(sources, references){
  activeEvidence={sources,references};
  $('sources').replaceChildren();$('reference-links').replaceChildren();$('source-count').textContent=sources.length;
  $('evidence-empty').hidden=!!(sources.length||references.length);
  sources.forEach((source,index)=>{
    const card=node('details',undefined,'source-card');card.id='source-'+source.id;card.open=index===0;
    const summary=node('summary',`${index+1}. ${source.title}`);
    const unknownDate={'en':'Not stated','zh-Hans':'未标注','zh-Hant':'未標註'}[ui];
    const externalLabel={'en':'Checked external page','zh-Hans':'已核对的外部网页','zh-Hant':'已核對的外部網頁'}[ui];
    summary.append(node('small',source.locator),node('small',`${source.language} · ${source.jurisdiction} · ${source.updated||unknownDate}`));
    if(source.source_origin==='external_verified_page')summary.append(node('small',externalLabel));
    const content=node('div',undefined,'source-content');
    content.append(node('p',source.locator,'locator'));
    const quote=node('blockquote',source.text);quote.lang=source.language;content.append(quote);
    content.append(node('p',`${t('updated')}: ${source.updated||unknownDate} · ${t('accessed')}: ${source.accessed_on}`,'locator'));
    const link=safeLink(source.url,t('viewOriginal'));link.className='source-link';content.append(link);
    if(source.source_id.startsWith('nhs-')){content.append(document.createTextNode(' · '));const license=safeLink('https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/','OGL v3.0');license.className='source-link';content.append(license);}
    content.append(node('p',source.attribution,'attribution'));card.append(summary,content);$('sources').append(card);
  });
  if(references.length){const wrap=node('div',undefined,'reference-section');wrap.append(node('strong',t('references')),node('p',t('referenceNote')));references.forEach(r=>wrap.append(safeLink(r.url,r.title)));$('reference-links').append(wrap);}
}
function inspect(response,id,reveal=true){renderSources(response.sources,response.reference_links);if(reveal)selectPanel('sources',true);if(id){const el=$('source-'+id);if(el){el.open=true;el.scrollIntoView({behavior:'smooth',block:'nearest'});}}}
function appendAnswer(response){
  const block=node('article',undefined,'message assistant-message'+(['urgent','seek_care'].includes(response.route)?' rule-urgent':''));
  const heading=node('div',undefined,'message-heading');const label=node('span',t('assistant'));label.dataset.i18n='assistant';heading.append(label);
  const mode=answerLabel(response);const tag=node('span',t(mode),'route-tag');tag.dataset.i18n=mode;heading.append(tag);block.append(heading);
  const body=node('div',undefined,'message-body');body.lang=response.language;
  if(response.mode!=='model'&&response.route!=='guided_support')body.append(node('p',response.message));
  if(response.photo?.observations?.length){const observations=node('div',undefined,'photo-observations');const title=node('strong',t('photoObservations'));title.dataset.i18n='photoObservations';observations.append(title,node('p',response.photo.message,'smallprint'));response.photo.observations.forEach(text=>observations.append(node('p',text)));body.append(observations);}
  if(response.notice)body.append(node('p',response.notice,'notice'));
  if(response.route==='extractive'&&response.sources.length){
    const source=response.sources[0];
    const excerpt=node('details',undefined,'inline-evidence');excerpt.open=true;
    excerpt.append(node('summary',`${t('source')} 1 · ${source.title} · ${source.locator}`));
    const quote=node('blockquote',source.text,'inline-quote');quote.lang=source.language;excerpt.append(quote);
    excerpt.append(safeLink(source.url,t('viewOriginal')),node('p',source.attribution,'smallprint'));
    body.append(excerpt);
  }
  response.claims.forEach(claim=>{const paragraph=node('p',claim.text+' ','answer-claim');claim.source_ids.forEach(id=>{const i=response.sources.findIndex(s=>s.id===id);const b=node('button',`[${i+1}]`,'citation');b.type='button';b.setAttribute('aria-label',`${t('source')} ${i+1}`);b.title=response.sources[i].title;b.onclick=()=>inspect(response,id);paragraph.append(b);});body.append(paragraph);});
  if(response.route==='guided_support')body.append(node('p',response.message));
  if(response.follow_up){
    const f=response.follow_up;
    if(response.mode==='model'&&f.questions?.length)body.append(node('p',f.questions.map(q=>q.text).join(' '),'follow-up-questions'));
    if(f.limited||f.declined)body.append(node('p',t('limited'),'smallprint'));
    if(f.reported.length){const details=node('details',undefined,'reported-details');details.append(node('summary',t('reported')));const list=node('ul');f.reported.forEach(fact=>{const suffix=fact.status==='unknown'?` (${t('unknown')})`:fact.status==='declined'?` (${t('declined')})`:fact.status==='unresolved'?` (${t('unresolved')})`:'';list.append(node('li',`${fact.label}: ${fact.text}${suffix}`));});details.append(list);body.append(details);}
    if(!f.active&&response.route!=='urgent')body.append(node('p',t('contextEnded'),'smallprint'));
  }
  const tools=node('div',undefined,'message-tools');
  if(response.mode==='model'&&response.sources.some(s=>s.source_id.startsWith('nhs-')))body.append(node('p','Contains public sector information licensed under the Open Government Licence v3.0.','smallprint'));
  if(response.sources.length||response.reference_links.length){const show=node('button',t('showSources'),'text-button');show.dataset.i18n='showSources';show.type='button';show.onclick=()=>inspect(response);tools.append(show);}
  const duplicate=node('button',t('copyAnswer'),'text-button');duplicate.dataset.i18n='copyAnswer';duplicate.type='button';duplicate.onclick=async()=>{try{const text=[...(response.mode==='model'?[]:[response.message]),...(response.photo?.observations?.length?[response.photo.message,...response.photo.observations]:[]),...response.claims.map(c=>c.text),...(response.mode==='model'?(response.follow_up?.questions||[]).map(q=>q.text):[]),...response.sources.map(s=>`${s.title}: ${s.url}`)].join('\n\n');await navigator.clipboard.writeText(text);duplicate.textContent=t('copied');}catch{duplicate.textContent=t('copyFailed');}};tools.append(duplicate);
  block.append(body,tools);$('chat').append(block);inspect(response,null,false);$('chat').scrollTop=$('chat').scrollHeight;
}
$('photo-add').onclick=()=>$('photo-file').click();
$('photo-camera').onclick=()=>$('photo-capture').click();
$('photo-file').onchange=event=>selectPhoto(event.target.files[0]);
$('photo-capture').onchange=event=>selectPhoto(event.target.files[0]);
$('photo-remove').onclick=clearPhoto;
$('ui-language').onchange=event=>{ui=event.target.value;applyLanguage();};
$('question-form').onsubmit=async event=>{
  event.preventDefault();if(pending||photoBusy)return;const attached=photoDraft;const question=$('question').value.trim()||(attached?t('photoDefault'):'');if(!question)return;
  document.body.classList.remove('is-home');selectPanel('conversation');
  const user=node('div',undefined,'message user-message');if(attached){const img=node('img',undefined,'chat-photo');img.src=attached.data;img.alt=t('photoAttached');user.append(img);}user.append(node('p',question));$('chat').append(user);
  const loading=node('p',t(attached?'photoProgress':status?.mode==='model'?'generating':'pending'),'pending');$('chat').append(loading);$('chat').scrollTop=$('chat').scrollHeight;
  $('submit').disabled=true;const controller=new AbortController();pending=controller;
  cancelSummary();markSummaries('summaryStale');renderSummaryControl();
  try{
    const response=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,image:attached?.data||null,answer_language:$('answer-language').value,source_language:$('source-language').value||null,context:complaint?.active?complaint.turns:[],context_questions:complaint?.active?complaint.question_history:[],reviewed_facts:complaint?.active?(complaint.reviewed_facts||[]):[]}),signal:controller.signal});
    if(!response.ok)throw new Error('Request failed');const data=await response.json();if(pending!==controller||controller.signal.aborted)return;loading.remove();complaint=data.follow_up||null;updateSummaryRecord(data);renderContext();appendAnswer(data);$('question').value='';if(photoDraft===attached)clearPhoto();
  }catch(error){loading.remove();if(error.name!=='AbortError')$('chat').append(node('p',t('error'),'error-message'));}
  finally{if(pending===controller){pending=null;$('submit').disabled=false;renderSummaryControl();}}
};
$('question').addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();$('question-form').requestSubmit();}});
$('new-topic').onclick=()=>{if(pending)pending.abort();pending=null;$('submit').disabled=false;resetContext();clearPhoto();selectPanel('conversation');$('chat').querySelectorAll('.pending').forEach(n=>n.remove());renderSources([],[]);$('question').value='';$('question').focus();};
$('clear').onclick=()=>{if(pending)pending.abort();pending=null;$('submit').disabled=false;resetContext();clearPhoto();$('chat').querySelectorAll('.message,.pending,.error-message').forEach(n=>n.remove());$('summary-results').replaceChildren();renderSummaryControl();document.body.classList.add('is-home');conversationScroll=0;renderSources([],[]);selectPanel('conversation');$('question').value='';$('question').focus();};
applyLanguage();
fetch('/api/status').then(r=>{if(!r.ok)throw new Error('Unavailable');return r.json();}).then(s=>{status=s;applyLanguage();}).catch(()=>{$('mode-label').textContent=t('error');$('submit').disabled=true;});
