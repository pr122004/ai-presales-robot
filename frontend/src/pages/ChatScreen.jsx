import React, { useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api/client";
import MessageList from "../components/MessageList";
import TextInputBox from "../components/TextInputBox";
import VoiceRecorder from "../components/VoiceRecorder";
import SpeakingAnimation from "../components/SpeakingAnimation";

const speakText = (text, onStart, onEnd) => {
  if (!window.speechSynthesis) return;
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "en-IN";
  utter.rate = 1;
  utter.pitch = 1;
  utter.onstart = onStart;
  utter.onend = onEnd;
  window.speechSynthesis.speak(utter);
};

const ChatScreen = ({ user }) => {
  const [messages, setMessages] = useState([
    {
      from: "bot",
      text: `Welcome ${user.name}! I’m your AI showroom assistant. You can ask me about any car, features, or offers.`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  const sendMessage = async (msgText) => {
    const text = (msgText ?? input).trim();
    if (!text) return;
    setInput("");
    setMessages((prev) => [...prev, { from: "user", text }]);
    setLoading(true);

    try {
      const res = await api.post("/chat", {
        userId: user.userId,
        message: text,
      });
      const botText = res.data.response;
      setMessages((prev) => [...prev, { from: "bot", text: botText }]);
      speakText(
        botText,
        () => setSpeaking(true),
        () => setSpeaking(false)
      );
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          from: "bot",
          text: "Sorry, I’m having trouble responding right now.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleVoiceResult = (transcript) => {
    setInput(transcript);
    // directly send after voice
    sendMessage(transcript);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center px-4">
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white/10 backdrop-blur-xl border border-white/20 rounded-3xl w-full max-w-3xl h-[90vh] flex flex-col shadow-2xl"
      >
        <header className="px-4 py-3 border-b border-white/10 flex items-center justify-between">
          <div>
            <h2 className="text-white font-semibold text-lg">
              AI Showroom Assistant
            </h2>
            <p className="text-white/60 text-xs">
              Serving: {user.name} ({user.phone})
            </p>
          </div>
          <SpeakingAnimation speaking={speaking || loading} />
        </header>

        <MessageList messages={messages} />

        <div className="px-4 py-3 border-t border-white/10 bg-slate-900/40">
          <div className="flex items-center justify-between mb-2">
            <p className="text-xs text-white/60">
              You can type or speak. I’ll answer in text and voice.
            </p>
            <VoiceRecorder onResult={handleVoiceResult} />
          </div>
          <TextInputBox
            value={input}
            onChange={setInput}
            onSend={() => sendMessage()}
            disabled={loading}
          />
        </div>
      </motion.div>
    </div>
  );
};

export default ChatScreen;
