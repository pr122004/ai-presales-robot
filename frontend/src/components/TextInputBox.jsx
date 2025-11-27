import React from "react";

const TextInputBox = ({ value, onChange, onSend, disabled }) => {
  const handleKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div className="flex items-center gap-2">
      <textarea
        rows={1}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKey}
        className="flex-1 rounded-2xl px-3 py-2 bg-white/80 border border-slate-200 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-400"
        placeholder="Ask me about any car..."
        disabled={disabled}
      />
      <button
        type="button"
        onClick={onSend}
        disabled={disabled || !value.trim()}
        className="px-4 py-2 rounded-2xl bg-blue-500 text-white text-sm font-medium disabled:opacity-60"
      >
        Send
      </button>
    </div>
  );
};

export default TextInputBox;
