import React from 'react';
import { RotateCcw, Trophy } from 'lucide-react';

interface ResultScreenProps {
  score: number;
  totalQuestions: number;
  onRestart: () => void;
}

const ResultScreen: React.FC<ResultScreenProps> = ({ score, totalQuestions, onRestart }) => {
  const percentage = Math.round((score / totalQuestions) * 100);
  
  let message = "Cần cố gắng thêm!";
  if (percentage >= 80) message = "Tuyệt vời! Xuất sắc!";
  else if (percentage >= 50) message = "Khá lắm, tiếp tục phát huy!";

  return (
    <div className="quiz-container animate-fade-in text-center flex-col items-center">
      <div className="glass-panel w-full max-w-2xl mx-auto py-12">
        <Trophy className="mx-auto text-yellow-400 mb-6" size={80} />
        
        <h2 className="text-4xl font-bold mb-2">Hoàn thành bài thi!</h2>
        <p className="text-xl text-gray-400 mb-8">{message}</p>
        
        <div className="flex justify-center items-end gap-2 mb-10">
          <span className="text-6xl font-extrabold text-gradient">{score}</span>
          <span className="text-2xl text-gray-400 font-bold mb-2">/ {totalQuestions}</span>
        </div>
        
        <button onClick={onRestart} className="btn btn-primary px-8">
          <RotateCcw size={20} />
          Chơi lại từ đầu
        </button>
      </div>
    </div>
  );
};

export default ResultScreen;
