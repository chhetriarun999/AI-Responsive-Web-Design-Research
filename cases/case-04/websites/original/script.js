document.getElementById('booking-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const arrival = document.getElementById('arrival').value;
  const guests = document.getElementById('guests').value;
  document.getElementById('status').textContent = `Demo request for ${guests} guest(s) on ${arrival}.`;
});
