import React, { useState } from "react";

const VoiceRecorder = ({ onResult }) => {
  const [recording, setRecording] = useState(false);

  const startRecognition = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition not supported in this browser.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => setRecording(true);
    recognition.onend = () => setRecording(false);
    recognition.onerror = () => setRecording(false);

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      onResult(transcript);
    };

    recognition.start();
  };

  return (
    <button
      type="button"
      onClick={startRecognition}
      className={`rounded-full px-4 py-2 border text-sm ${
        recording
          ? "border-red-400 text-red-400"
          : "border-blue-400 text-blue-400"
      }`}
    >
      {recording ? "Listening..." : "Speak"}
    </button>
  );
};

export default VoiceRecorder;
