import React from "react";
import { motion } from "framer-motion";

const ChatBubble = ({ from, text }) => {
  const isUser = from === "user";
  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      className={`flex w-full mb-2 ${isUser ? "justify-end" : "justify-start"}`}
    >
      <div
        className={`max-w-[75%] px-4 py-2 rounded-2xl text-sm shadow-md ${
          isUser
            ? "bg-blue-500 text-white rounded-br-none"
            : "bg-white text-slate-900 rounded-bl-none"
        }`}
      >
        {text}
      </div>
    </motion.div>
  );
};

export default ChatBubble;
