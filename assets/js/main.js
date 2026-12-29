// 지도 건물과 메뉴를 서로 연결: 한쪽에 마우스를 올리면 같은 항목이 함께 켜진다
const items = document.querySelectorAll('[data-key]');
const light = key => items.forEach(el => el.classList.toggle('on', el.dataset.key === key));
document.querySelectorAll('a[data-key]').forEach(a => {
  a.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') light(a.dataset.key); });
  a.addEventListener('pointerleave', () => light(null));
  a.addEventListener('focus', () => { if (a.matches(':focus-visible')) light(a.dataset.key); });
  a.addEventListener('blur', () => light(null));
});
