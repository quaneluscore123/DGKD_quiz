import React, { useState, useEffect } from 'react';
import { ArrowRight, CheckCircle2, XCircle } from 'lucide-react';
import type { Question } from '../App';
import clsx from 'clsx';

interface QuizScreenProps {
  question: Question;
  currentIndex: number;
  totalQuestions: number;
  onAnswer: (isCorrect: boolean) => void;
  onNext: () => void;
}

const QuizScreen: React.FC<QuizScreenProps> = ({ 
  question, 
  currentIndex, 
  totalQuestions, 
  onAnswer, 
  onNext 
}) => {
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [isAnswered, setIsAnswered] = useState(false);

  useEffect(() => {
    setSelectedOption(null);
    setIsAnswered(false);
  }, [question.id]);

  const handleOptionClick = (index: number) => {
    if (isAnswered) return;
    
    setSelectedOption(index);
    setIsAnswered(true);
    
    const isCorrect = index === question.correctAnswer;
    onAnswer(isCorrect);
  };

  const getOptionLetter = (index: number) => {
    return String.fromCharCode(65 + index); // A, B, C, D
  };

  return (
    <div className="quiz-container animate-fade-in">
      <div className="progress-container">
        <div 
          className="progress-fill" 
          style={{ width: `${((currentIndex + 1) / totalQuestions) * 100}%` }}
        />
      </div>
      
      <div className="flex justify-between items-center mb-6">
        <span className="text-gray-400 font-bold">
          Câu hỏi {currentIndex + 1} / {totalQuestions}
        </span>
      </div>

      <div className="glass-panel mb-8">
        <h2 className="text-2xl mb-4 font-semibold whitespace-pre-wrap">
          {question.question.includes('{{IMAGE}}') ? (
            question.question.split('{{IMAGE}}').map((part, idx, arr) => (
              <React.Fragment key={idx}>
                {part}
                {idx < arr.length - 1 && question.image && (
                  <div className="my-6 flex justify-center w-full">
                    <img 
                      src={question.image} 
                      alt="Question illustration" 
                      className="max-w-full h-auto rounded-lg shadow-lg border border-gray-700 max-h-80 object-contain"
                    />
                  </div>
                )}
              </React.Fragment>
            ))
          ) : (
            <>
              {question.question}
              {question.image && (
                <div className="my-6 flex justify-center w-full">
                  <img 
                    src={question.image} 
                    alt="Question illustration" 
                    className="max-w-full h-auto rounded-lg shadow-lg border border-gray-700 max-h-80 object-contain"
                  />
                </div>
              )}
            </>
          )}
        </h2>
      </div>

      <div className="flex flex-col gap-4">
        {question.options.map((option, index) => {
          const isCorrect = index === question.correctAnswer;
          const isSelected = index === selectedOption;
          
          let optionClass = "";
          if (isAnswered) {
            if (isCorrect) optionClass = "correct";
            else if (isSelected) optionClass = "incorrect";
          }

          return (
            <button
              key={index}
              onClick={() => handleOptionClick(index)}
              disabled={isAnswered}
              className={clsx("btn-option", optionClass)}
            >
              <span className="option-letter">{getOptionLetter(index)}</span>
              <span className="flex-1">{option}</span>
              
              {isAnswered && isCorrect && <CheckCircle2 className="text-green-400 ml-2" />}
              {isAnswered && isSelected && !isCorrect && <XCircle className="text-red-400 ml-2" />}
            </button>
          );
        })}
      </div>

      {isAnswered && (
        <div className="mt-8 flex justify-end animate-fade-in">
          <button onClick={onNext} className="btn btn-primary">
            Tiếp theo <ArrowRight size={20} />
          </button>
        </div>
      )}
    </div>
  );
};

export default QuizScreen;
