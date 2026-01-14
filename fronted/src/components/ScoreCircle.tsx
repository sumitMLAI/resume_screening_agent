import React, { useEffect, useState } from 'react';

interface ScoreCircleProps {
  score: number;
  size?: number;
  strokeWidth?: number;
}

export const ScoreCircle: React.FC<ScoreCircleProps> = ({
  score,
  size = 200,
  strokeWidth = 12,
}) => {
  const [animatedScore, setAnimatedScore] = useState(0);
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  
  // Ensure valid score (0-100)
  const validScore = Math.max(0, Math.min(100, isNaN(score) ? 0 : score));
  const offset = circumference - (animatedScore / 100) * circumference;

  useEffect(() => {
    let frame = 0;
    const totalFrames = 60;
    const interval = setInterval(() => {
      frame++;
      const progress = frame / totalFrames;
      const easeOutQuart = 1 - Math.pow(1 - progress, 4);
      setAnimatedScore(Math.round(validScore * easeOutQuart));

      if (frame >= totalFrames) {
        clearInterval(interval);
      }
    }, 20);

    return () => clearInterval(interval);
  }, [validScore]);

  const getColor = () => {
    if (animatedScore >= 80) return '#22c55e';
    if (animatedScore >= 60) return '#3b82f6';
    if (animatedScore >= 40) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width={size} height={size} className="transform -rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="#e5e7eb"
          strokeWidth={strokeWidth}
          fill="none"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={getColor()}
          strokeWidth={strokeWidth}
          fill="none"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="transition-all duration-500"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-5xl font-bold text-gray-900">{animatedScore}%</span>
        <span className="text-sm text-gray-500 mt-1">Overall Score</span>
      </div>
    </div>
  );
};
