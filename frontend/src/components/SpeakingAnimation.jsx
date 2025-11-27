import React from "react";
import { motion } from "framer-motion";

const barVariant = {
  animate: {
    scaleY: [0.5, 1.2, 0.7],
    transition: {
      repeat: Infinity,
      repeatType: "mirror",
      duration: 0.6,
    },
  },
};

const SpeakingAnimation = ({ speaking }) => {
  if (!speaking) return null;
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4].map((i) => (
        <motion.div
          key={i}
          variants={barVariant}
          animate="animate"
          className="w-1 h-4 bg-blue-400 rounded-full"
        />
      ))}
    </div>
  );
};

export default SpeakingAnimation;
