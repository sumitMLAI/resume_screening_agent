import React from 'react';
import { Brain, Sparkles } from 'lucide-react';

interface LogoProps {
  size?: 'sm' | 'md' | 'lg';
  showText?: boolean;
  className?: string;
}

export const Logo: React.FC<LogoProps> = ({ size = 'md', showText = true, className = '' }) => {
  const sizeClasses = {
    sm: {
      icon: 'w-6 h-6',
      container: 'p-1.5',
      text: 'text-sm',
      subtext: 'text-xs',
    },
    md: {
      icon: 'w-8 h-8',
      container: 'p-2',
      text: 'text-lg',
      subtext: 'text-xs',
    },
    lg: {
      icon: 'w-10 h-10',
      container: 'p-2.5',
      text: 'text-xl',
      subtext: 'text-sm',
    },
  };

  const sizes = sizeClasses[size];

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <div className="relative group">
        {/* Animated background glow */}
        <div className="absolute inset-0 bg-gradient-to-br from-blue-400 to-purple-500 rounded-xl blur-lg opacity-30 group-hover:opacity-50 transition-opacity duration-300 animate-pulse" />
        
        {/* Main icon container */}
        <div className={`relative bg-gradient-to-br from-blue-600 to-blue-700 ${sizes.container} rounded-xl shadow-lg group-hover:shadow-xl transition-all duration-300 group-hover:scale-110 group-hover:-translate-y-0.5`}>
          <Brain className={`${sizes.icon} text-white`} />
          
          {/* Sparkle effect */}
          <div className="absolute -top-1 -right-1">
            <Sparkles className={`${size === 'sm' ? 'w-3 h-3' : size === 'md' ? 'w-4 h-4' : 'w-5 h-5'} text-yellow-400 animate-pulse`} />
          </div>
        </div>
      </div>

      {showText && (
        <div className="flex flex-col animate-fadeIn">
          <span className={`${sizes.text} font-bold bg-gradient-to-r from-blue-600 to-blue-800 bg-clip-text text-transparent leading-none`}>
            Resume Screener
          </span>
          <span className={`${sizes.subtext} text-gray-500 font-medium`}>
            AI-Powered Hiring
          </span>
        </div>
      )}
    </div>
  );
};

export const LogoSmall: React.FC<{ className?: string }> = ({ className = '' }) => (
  <Logo size="sm" showText={false} className={className} />
);

export const LogoLarge: React.FC<{ className?: string }> = ({ className = '' }) => (
  <Logo size="lg" showText={true} className={className} />
);

