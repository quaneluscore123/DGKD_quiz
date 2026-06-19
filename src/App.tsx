import { useState } from 'react';
import StartScreen from './components/StartScreen';
import QuizScreen from './components/QuizScreen';
import ResultScreen from './components/ResultScreen';
import quizDataRaw from './data/quiz.json';

// Type definition for Quiz Question
export interface Question {
  id: number;
  question: string;
  image: string | null;
  options: string[];
  correctAnswer: number;
}

const quizData: Question[] = quizDataRaw as Question[];

function App() {
  const [status, setStatus] = useState<'start' | 'playing' | 'result'>('start');
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [score, setScore] = useState(0);

  const startQuiz = () => {
    setStatus('playing');
    setCurrentQuestionIndex(0);
    setScore(0);
  };

  const handleAnswer = (isCorrect: boolean) => {
    if (isCorrect) {
      setScore((prev) => prev + 1);
    }
  };

  const nextQuestion = () => {
    if (currentQuestionIndex < quizData.length - 1) {
      setCurrentQuestionIndex((prev) => prev + 1);
    } else {
      setStatus('result');
    }
  };

  const restartQuiz = () => {
    setStatus('start');
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen">
      {status === 'start' && (
        <StartScreen onStart={startQuiz} totalQuestions={quizData.length} />
      )}
      
      {status === 'playing' && (
        <QuizScreen 
          question={quizData[currentQuestionIndex]} 
          currentIndex={currentQuestionIndex}
          totalQuestions={quizData.length}
          onAnswer={handleAnswer}
          onNext={nextQuestion}
        />
      )}
      
      {status === 'result' && (
        <ResultScreen 
          score={score} 
          totalQuestions={quizData.length} 
          onRestart={restartQuiz} 
        />
      )}
    </div>
  );
}

export default App;
