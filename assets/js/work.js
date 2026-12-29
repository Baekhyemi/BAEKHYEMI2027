// 주소 끝의 #museum / #popup / #event 로 분류를 고른다
const names = { all: '전체', museum: '박물관', popup: '팝업', event: '이벤트' };
function pick() {
  const hash = location.hash.slice(1);
  const cat = names[hash] ? hash : 'all';
  document.querySelectorAll('.cards > li').forEach(li => { li.hidden = cat !== 'all' && li.dataset.cat !== cat; });
  document.querySelectorAll('.chips a').forEach(a => {
    if (a.dataset.cat === cat) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  });
  document.getElementById('cat-kr').textContent = names[cat];
}
addEventListener('hashchange', pick);
pick();
