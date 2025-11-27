import React, { useState } from "react";
import { motion } from "framer-motion";
import { api } from "../api/client";

const WelcomeForm = ({ onUserCreated }) => {
  const [form, setForm] = useState({ name: "", email: "", phone: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!form.name || !form.phone) {
      setError("Name and phone are required.");
      return;
    }
    try {
      setLoading(true);
      const res = await api.post("/create-user", {
        username: form.name,
        email: form.email,
        phone: form.phone,
      });
      onUserCreated({
        userId: res.data.userId,
        name: form.name,
        email: form.email,
        phone: form.phone,
      });
    } catch (err) {
      setError("Failed to create user. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center px-4">
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white/10 backdrop-blur-xl border border-white/20 rounded-3xl max-w-md w-full p-8 shadow-2xl"
      >
        <h1 className="text-3xl font-semibold text-white mb-2">
          Welcome to the AI Showroom
        </h1>
        <p className="text-white/70 mb-6">
          Please fill your details to start your personalized experience.
        </p>

        <form className="space-y-4" onSubmit={handleSubmit}>
          <div>
            <label className="block text-white/80 mb-1 text-sm">Name</label>
            <input
              name="name"
              value={form.name}
              onChange={handleChange}
              className="w-full rounded-xl px-3 py-2 bg-white/5 border border-white/20 text-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              placeholder="Your name"
            />
          </div>
          <div>
            <label className="block text-white/80 mb-1 text-sm">Email</label>
            <input
              name="email"
              value={form.email}
              onChange={handleChange}
              className="w-full rounded-xl px-3 py-2 bg-white/5 border border-white/20 text-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label className="block text-white/80 mb-1 text-sm">Contact No.</label>
            <input
              name="phone"
              value={form.phone}
              onChange={handleChange}
              className="w-full rounded-xl px-3 py-2 bg-white/5 border border-white/20 text-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              placeholder="1234567890"
            />
          </div>

          {error && <p className="text-red-400 text-sm">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-4 py-2 rounded-xl bg-blue-500 hover:bg-blue-600 transition text-white font-medium disabled:opacity-60"
          >
            {loading ? "Starting..." : "Start"}
          </button>
        </form>
      </motion.div>
    </div>
  );
};

export default WelcomeForm;
