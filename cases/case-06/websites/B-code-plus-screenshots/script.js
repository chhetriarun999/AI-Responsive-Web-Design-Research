const form = document.getElementById('booking-form');
const status = document.getElementById('status');
const booking = document.getElementById('booking');
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const arrival = document.getElementById('arrival').value;
  const guests = document.getElementById('guests').value;
  const copy = document.createElement('div');
  copy.className = 'confirmation-copy';
  const message = document.createElement('p');
  message.textContent = `Demo request for ${guests} guest(s) on ${arrival}.`;
  const code = document.createElement('span');
  code.className = 'confirmation-code';
  code.textContent = `HARBOUR-${arrival.replaceAll('-', '')}-${guests}-CONFIRMATION-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789`;
  copy.append(message, code);
  const dismiss = document.createElement('button');
  dismiss.type = 'button';
  dismiss.className = 'dismiss';
  dismiss.textContent = 'Dismiss';
  dismiss.addEventListener('click', () => {
    status.replaceChildren();
    booking.classList.remove('has-result');
  });
  status.replaceChildren(copy, dismiss);
  booking.classList.add('has-result');
});
