// A copy button on every command.
const icon = path => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${path}</svg>`;
const copy = icon('<rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6.5A2.5 2.5 0 0 0 13.5 4h-7A2.5 2.5 0 0 0 4 6.5v7A2.5 2.5 0 0 0 6.5 16H8"/>');
const check = icon('<path d="M5 12.5l4.5 4.5L19 7.5"/>');
// The words in Chinese and Japanese are on the page's body.
const { copy: copyWord = 'Copy', copied = 'Copied', byHand = 'Select the command and copy it' } = document.body.dataset;
for (const box of document.querySelectorAll('.cmd')) {
  const button = document.createElement('button');
  const show = (mark, label) => { button.innerHTML = mark; button.setAttribute('aria-label', label); button.title = label; };
  button.type = 'button';
  show(copy, copyWord);
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(box.querySelector('code').textContent);
      show(check, copied);
    } catch { button.title = byHand; }
    setTimeout(() => show(copy, copyWord), 1600);
  });
  box.append(button);
}
