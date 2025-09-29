let mediaRecorder;
let audioChunks = [];

const recordButton = document.getElementById('recordButton');
const transcriptionDiv = document.getElementById('transcription');

recordButton.addEventListener('click', async () => {
    if (recordButton.dataset.recording === 'true') {
        // Stop recording
        mediaRecorder.stop();
        recordButton.textContent = 'Start Recording';
        recordButton.dataset.recording = 'false';
        return;
    }

    // Start recording
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    
    // Aquí no forzamos 'audio/wav' ya que no es válido. Dejamos que el navegador use el codec por defecto.
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    mediaRecorder.ondataavailable = (event) => {
        audioChunks.push(event.data);
    };

    mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunks);
        const arrayBuffer = await audioBlob.arrayBuffer();
        const wavBlob = new Blob([arrayBuffer], { type: 'audio/wav' });  // tipo declarado, pero aún será WebM internamente

        const formData = new FormData();
        formData.append('audio', wavBlob, 'recording.wav');

        const response = await fetch('/transcribe', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        transcriptionDiv.textContent = result.text || 'Error: ' + result.error;

        stream.getTracks().forEach(track => track.stop());
    };

    mediaRecorder.start();
    recordButton.textContent = 'Stop Recording';
    recordButton.dataset.recording = 'true';
});
