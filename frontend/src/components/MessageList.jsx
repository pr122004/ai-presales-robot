import React, { useEffect, useRef } from "react";
import ChatBubble from "./ChatBubble";

const MessageList = ({ messages }) => {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="flex-1 overflow-y-auto px-3 py-2">
      {messages.map((m, idx) => (
        <ChatBubble key={idx} from={m.from} text={m.text} />
      ))}
      <div ref={bottomRef} />
    </div>
  );
};

export default MessageList;
