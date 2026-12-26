'use strict';
const $ = selector => document.querySelector(selector);
const icon = name => `<svg aria-hidden="true"><use href="#${name}"/></svg>`;
const release = 'https://github.com/Jihooni97/Tiny-Loops/releases/download/v1.0.0/';
const runners = [
  ["ouroboros", "ethereal", "무한의 뱀", "Ouroboros", "뱀이 꼬리를 물면 금빛 문양이 떠올라요.", "A golden seal appears as the serpent bites its tail."],
  ["phoenix-reborn", "ethereal", "불사조", "Phoenix Reborn", "불씨가 모여 불사조의 날개로 피어나요.", "Embers gather into wings of fire."],
  ["clockwork-heart", "ethereal", "기계 심장", "Clockwork Heart", "톱니바퀴가 돌고 루비가 맥박처럼 빛나요.", "A ruby pulses as brass gears turn."],
  ["nevermore", "ethereal", "그림자 까마귀", "Nevermore", "흩어진 깃털이 붉은 눈의 까마귀로 변해요.", "Loose feathers form a red-eyed raven."],
  ["shattered-time", "ethereal", "시간의 파편", "Shattered Time", "모래가 거꾸로 흐르며 깨진 모래시계가 되살아나요.", "Time rewinds and the hourglass mends."],
  ["thunder-stallion", "ethereal", "뇌신의 군마", "Thunder Stallion", "푸른 군마가 질주하다 번개로 변해요.", "A galloping stallion turns into lightning."],
  ["fallen-king", "omens", "왕의 귀환", "Fallen King", "푸른 불꽃 속에서 해골 왕이 눈을 떠요.", "Blue flames rise as the skeletal king awakens."],
  ["other-side", "omens", "차원의 문", "Other Side", "사막의 문이 열리면 고리가 있는 행성이 보여요.", "A door in the desert opens onto a ringed planet."],
  ["last-voyage", "omens", "마지막 항해", "The Last Voyage", "파도가 배를 삼키면 심해의 괴수가 눈을 떠요.", "A wave swallows the ship. An eye opens below."],
  ["ink-dragon", "omens", "묵룡 · 여의주", "Ink Dragon · The Pearl", "금빛 눈을 뜬 묵룡이 여의주를 쫓아요.", "A dragon pursues a glowing pearl."],
  ["divine-eye", "omens", "신의 눈 · 계시", "Divine Eye · Oracle", "번개가 치면 금빛 눈의 동공이 좁아져요.", "Lightning strikes and the pupil narrows."],
  ["last-impact", "omens", "멸망의 순간 · 충격파", "Last Impact · Shockwave", "운석이 떨어지자 충격파가 도시를 뒤덮어요.", "A shock wave sweeps across the city."],
  ["abyssal-dread", "omens", "심해의 공포 · 유인등", "Abyssal Dread · Lure", "푸른 불빛 뒤로 괴수의 이빨이 드러나요.", "A blue light reveals a row of fangs."],
  ["red-divide", "omens", "일섬 · 잔광", "Red Divide · Afterglow", "검을 뽑는 순간 붉은 해가 둘로 갈라져요.", "A sword stroke splits the crimson sun."],
  ["aureole", "beyond", "금빛 블랙홀", "Golden Halo", "검은 하늘에 금빛 원반이 휘어져요.", "A golden disk bends around a black hole."],
  ["event-horizon", "beyond", "블랙홀", "Event Horizon", "별빛이 소용돌이 속으로 빨려 들어가요.", "Starlight spirals into the dark."],
  ["cloud-whale", "beyond", "하늘을 나는 고래", "Cloud Whale", "고래가 노을빛 구름 위로 별을 뿜어요.", "A whale spouts stars above the clouds."],
  ["planet-fishing", "beyond", "외계인의 지구 낚시", "Planet Fishing", "달에 앉은 외계인이 지구를 낚아 올려요.", "An alien reels in Earth from the Moon."],
  ["diamond-ring", "eclipse", "개기일식 · 풍경", "Diamond Ring · Lake", "해가 가려지면 호수 위로 코로나가 빛나요.", "A solar corona glows above the lake."],
  ["blood-moon", "eclipse", "개기월식 · 풍경", "Blood Moon · Lake", "달을 따라 호수도 붉게 물들어요.", "The lake turns red with the Moon."],
  ["diamond-ring-clear", "eclipse", "개기일식 · 투명", "Diamond Ring · Clear", "햇빛 한 점이 다이아몬드처럼 빛나요.", "The last sliver of sunlight flares like a diamond."],
  ["blood-moon-clear", "eclipse", "개기월식 · 투명", "Blood Moon · Clear", "지구의 그림자가 달을 붉게 물들여요.", "Earth’s shadow turns the Moon copper red."],
  ["beatcat", "vol2", "비트냥", "Beat Cat", "박자에 맞춰 고개를 까딱여요.", "A kitten nods along to the beat."],
  ["kickflip", "vol2", "킥플립 토끼", "Kickflip", "토끼가 뛰면 보드가 한 바퀴 돌아요.", "A bunny flips its board midair."],
  ["matcha", "vol2", "말차에 퐁당", "Matcha Dip", "말차 라테 속 물범이 빼꼼 고개를 내밀어요.", "A seal peeks out of a matcha latte."],
  ["pinkline", "vol2", "선셋 드라이브", "Sunset Drive", "분홍 스포츠카가 노을 진 도시를 달려요.", "A pink coupe races past the sunset skyline."],
  ["moonjelly", "vol2", "달빛 해파리", "Moon Jelly", "푸른빛 해파리가 물방울 사이를 헤엄쳐요.", "A glowing jellyfish drifts among bubbles."],
  ['catnap', 'ufo', 'UFO와 고양이', 'Catnap', '치즈 고양이가 우주로 떠나요.', 'An orange tabby takes an unexpected trip.'],
  ['heavyhog', 'ufo', '돼지가 너무 무거워', 'Heavy Hog', '돼지는 그대로, UFO만 쿵!', 'The pig stays put. The saucer comes down.'],
  ['winterlight', 'winter', '오로라 산장', 'Aurora Cabin', '눈 덮인 산장 위로 오로라가 일렁여요.', 'A warm window under the northern lights.'],
  ['snowglow', 'winter', '눈과 별똥별', 'Snow and Starlight', '푸른 눈밭 위로 별똥별이 스쳐요.', 'Golden trails over blue snowdrifts.'],
  ['snowfall', 'winter', '눈과 유성의 밤', 'Snow and Meteors', '까만 밤하늘에서 함박눈이 내려요.', 'Big snowflakes against a black sky.']
].map(([id, group, ko, en, krText, enText]) => {
  const image = new Image();
  image.onload = () => draw();
  image.src = 'gallery/' + id + '.png' + (group === 'omens' ? '?v=remaster' : '');
  return {id, group, ko, en, krText, enText, image};
});
const words = {
  ko: {
    collection:'RunCat Neo용 비공식 러너 모음',
    tagline:'당신의 메뉴 막대에 작은 즐거움을.',
    guide:'설치 방법', all:'전체', ethereal:'환영', omens:'전조', beyond:'공상과학', eclipse:'일식·월식', vol2:'Vol. 2', extra:'기타', winter:'겨울밤', ufo:'UFO', groups:'러너 종류',
    pause:'모두 일시정지', play:'모두 재생', stop:'일시정지', start:'재생', close:'닫기',
    preview:'미리보기', download:'ZIP 다운로드', actual:'메뉴 막대 크기', size:'72 × 36 px · 30 프레임',
    feedback:'러너 제안 및 오류 제보 ↗', unofficial:'RunCat Neo 개발팀과 제휴하지 않은 독립 프로젝트입니다.',
    steps:[
      'Mac에 <a href="https://apps.apple.com/kr/app/runcat-neo/id6757801838">RunCat Neo</a>를 설치하고 원하는 러너의 <b>ZIP</b>을 다운로드하세요. 압축은 풀지 마세요.',
      '메뉴 막대에서 RunCat Neo를 열고 <b>설정 → 러너 → 사용자 설정 러너</b>로 이동하세요.',
      '<b>사용자 설정 러너 추가</b> 옆의 화살표를 눌러 <b>ZIP에서 가져오기</b>를 선택하세요.',
      '받은 ZIP을 열어 미리보기를 확인한 뒤 저장하세요. 목록에서 새 러너를 선택하면 끝이에요.'
    ], tip:'ZIP 대신 폴더가 보이나요? 브라우저에서 자동 압축 해제를 끄고 다시 다운로드하세요.'
  },
  en: {
    collection:'Unofficial runners for RunCat Neo',
    tagline:'Little animations. Big personality.',
    guide:'How to install', all:'All', ethereal:'Ethereal', omens:'Omens', beyond:'Beyond', eclipse:'Eclipse', vol2:'Vol. 2', extra:'More', winter:'Winter nights', ufo:'UFO', groups:'Runner categories',
    pause:'Pause all', play:'Play all', stop:'Pause', start:'Play', close:'Close',
    preview:'Preview', download:'Download ZIP', actual:'Menu bar size', size:'72 × 36 px · 30 frames',
    feedback:'Ideas and feedback ↗', unofficial:'Independent project. No affiliation with the RunCat Neo team.',
    steps:[
      'Install <a href="https://apps.apple.com/app/id6757801838">RunCat Neo</a> on your Mac. Download a runner <b>ZIP</b> and keep it zipped.',
      'Open RunCat Neo in your menu bar and go to <b>Settings → Runner → Custom Runners</b>.',
      'Click the arrow next to <b>Add Custom Runner</b> and choose <b>Import from ZIP</b>.',
      'Open your ZIP, check the preview and save it. Select the new runner from the list.'
    ], tip:'Got a folder instead? Disable automatic extraction in your browser and download the ZIP again.'
  }
};
const modal = $('#modal');
const lang = $('#language');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let locale = navigator.language.startsWith('ko') ? 'ko' : 'en';
try { locale = localStorage.getItem('gallery-language') === 'en' ? 'en' :
               localStorage.getItem('gallery-language') === 'ko' ? 'ko' : locale; } catch {}
function selectedGroup() {
  if (location.hash === '#omens-ii') history.replaceState(null, '', '#omens');
  const key = location.hash.slice(1);
  return runners.some(r => r.group === key) ? key : 'all';
}
let group=selectedGroup(), playing=!reduced.matches, frame=0, current=null, previewFrame=0, previewPlaying=false;
const tr = key => words[locale][key];
const caption = r => locale==='ko' ? r.krText : r.enText;
const screen = id => `<canvas data-id="${id}" width="72" height="36" aria-hidden="true"></canvas>`;
function draw() {
  document.querySelectorAll('canvas[data-id]').forEach(canvas=>{
    const r=runners.find(item=>item.id===canvas.dataset.id);
    if(!r.image.naturalWidth) return;
    const index=canvas.closest('dialog') ? previewFrame : frame;
    const ctx=canvas.getContext('2d');
    ctx.clearRect(0,0,72,36);
    ctx.drawImage(r.image,72*index,0,72,36,0,0,72,36);
  });
}
function updateMotion(){
  const label=tr(playing?'pause':'play');
  $('#motion').innerHTML=icon(playing?'pause':'play')+'<span>'+label+'</span>';
  $('#motion').setAttribute('aria-label',label);
  document.body.classList.toggle('stopped',!playing||modal.open);
}
function gallery(){
  document.documentElement.lang=locale;
  document.title='Tiny Loops · '+tr('collection');
  lang.value=locale;
  $('#current-lang').textContent=lang.selectedOptions[0].text;
  document.querySelectorAll('[data-t]').forEach(el=>el.textContent=tr(el.dataset.t));
  $('.filters').setAttribute('aria-label',tr('groups'));
  $('.filters').innerHTML=['all','ethereal','omens','beyond','eclipse','vol2','ufo','winter','extra'].map(g=>{
    const count=runners.filter(r=>g==='all'||r.group===g).length;
    if (!count) return '';
    return `<button data-group="${g}" aria-pressed="${g===group}">${tr(g)}<span>${count}</span></button>`;
  }).join('');
  $('.grid').dataset.group=group;
  $('.grid').innerHTML=runners.filter(r=>group==='all'||r.group===group).map(r=>`
    <article>
      <button class="preview ${r.id}" data-open="${r.id}" aria-label="${r[locale]} · ${tr('preview')}">
        ${screen(r.id)}<span class="expand">${icon('expand')}</span>
      </button>
      <div class="details">
        <div><h2>${r[locale]}</h2><p>${caption(r)}</p></div>
        <a class="download" aria-label="${r[locale]} · ${tr('download')}" href="${release+r.id}.zip">${icon('download')} ZIP</a>
      </div>
    </article>`).join('');
  updateMotion();
  draw();
}
function openPanel(html){
  $('.dismiss').setAttribute('aria-label',tr('close'));
  $('#content').innerHTML=html;
  modal.showModal();
  modal.scrollTop=0;
  updateMotion();
}
function preview(r) {
  current=r;
  previewFrame=0;
  previewPlaying=playing;
  openPanel(`
    <h2 id="heading">${r[locale]}</h2><p class="caption">${caption(r)}</p>
    <div class="preview ${r.id}">${screen(r.id)}</div>
    <div class="controls"><span>${tr('size')}</span><button class="playback"></button></div>
    <div class="caption">${tr('actual')}</div>
    <div class="menubar">${screen(r.id)}${icon('wifi')}${icon('battery')} 9:41</div>
    <a class="primary" href="${release+r.id}.zip">${icon('download')} ${tr('download')}</a>`);
  const toggle=$('.playback');
  const label=()=>toggle.innerHTML=icon(previewPlaying?'pause':'play')+tr(previewPlaying?'stop':'start');
  toggle.onclick=()=>{previewPlaying=!previewPlaying;label();};
  label();
  draw();
}
$('#guide').onclick=()=>openPanel(`<h2 id="heading">${tr('guide')}</h2><ol>${tr('steps').map(step=>'<li><span>'+step+'</span></li>').join('')}</ol><p class="note">${tr('tip')}</p>`);
$('.dismiss').onclick=()=>modal.close();
modal.onclick=e=>{if(e.target===modal) modal.close();};
modal.onclose=()=>{current=null;updateMotion();};
lang.onchange=()=>{
  locale=lang.value;
  try {localStorage.setItem('gallery-language',locale);} catch {}
  gallery();
};
$('.filters').onclick=e=>{
  const button=e.target.closest('button');
  if(!button)return;
  group=button.dataset.group;
  history.replaceState(null,'',group==='all' ? location.href.split('#')[0] : '#'+group);
  gallery();
  $('.filters [aria-pressed=true]').focus({preventScroll:true});
};
window.addEventListener('hashchange',()=>{
  group=selectedGroup();
  gallery();
});
$('.grid').onclick=e=>{
  const button=e.target.closest('[data-open]');
  if(button) preview(runners.find(r=>r.id===button.dataset.open));
};
$('#motion').onclick=()=>{playing=!playing;updateMotion();};
gallery();
setInterval(()=>{
  if(document.hidden)return;
  if(modal.open){
    if(!current||!previewPlaying)return;
    previewFrame=(previewFrame+1)%30;
  }else{
    if(!playing)return;
    frame=(frame+1)%30;
  }
  draw();
},125);
