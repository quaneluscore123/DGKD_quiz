import React from 'react';
import { PlayCircle } from 'lucide-react';

interface StartScreenProps {
  onStart: () => void;
  totalQuestions: number;
}

const StartScreen: React.FC<StartScreenProps> = ({ onStart, totalQuestions }) => {
  return (
    <div className="quiz-container animate-fade-in text-center">
      <div className="glass-panel animate-float">
        <h1 className="text-5xl font-bold mb-4">
          <span className="text-gradient">Premium</span> Quizizz Clone
        </h1>
        <p className="text-gray-400 text-2xl mb-8">
          Sẵn sàng thử thách với {totalQuestions} câu hỏi?
        </p>
        
        <button onClick={onStart} className="btn btn-primary text-2xl px-8 py-4">
          <PlayCircle size={28} />
          Bắt đầu ngay
        </button>
      </div>
    </div>
  );
};

export default StartScreen;
