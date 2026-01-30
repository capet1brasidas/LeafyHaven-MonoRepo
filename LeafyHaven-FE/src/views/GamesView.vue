<script setup lang="ts">
import { ref } from 'vue'

// 游戏数据
const questions = ref([
  {
    id: 1,
    question: "Despite upfront costs, why are green roofs often cost-effective in the long run?",
    options: [
      "A. Because cities offer rebates/incentives, they save energy, and they extend roof lifespan",
      "B. Because they require no maintenance at all",
      "C. Because the upfront cost is very low",
      "D. Because only rural areas provide funding"
    ],
    correctAnswer: "A",
    explanation: "Green roofs are cost-effective because cities offer rebates and incentives, they save energy costs, and they extend the roof's lifespan, making the initial investment worthwhile over time."
  },
  {
    id: 2,
    question: "Why don't properly installed green roofs typically increase leak risk?",
    options: [
      "A. Because modern assemblies use root barriers, waterproofing, and drainage layers that protect the membrane and allow inspection",
      "B. Because plants naturally seal all cracks without any layers",
      "C. Because green roofs don't need waterproofing at all",
      "D. Because leaks aren't important on roofs"
    ],
    correctAnswer: "A",
    explanation: "Modern green roof assemblies use multiple protective layers including root barriers, waterproofing membranes, and drainage systems that actually protect the roof membrane better than conventional roofs."
  },
  {
    id: 3,
    question: "What's a realistic maintenance pattern for an extensive green roof?",
    options: [
      "A. Hardy sedum mixes with minimal upkeep: seasonal checks, clearing drains, and occasional spot-watering in heatwaves",
      "B. Daily fertilising and mowing like a lawn",
      "C. No maintenance is ever required",
      "D. Full replanting every year"
    ],
    correctAnswer: "A",
    explanation: "Extensive green roofs use hardy, drought-tolerant plants like sedum that require minimal maintenance - typically just seasonal inspections and occasional watering during extreme heat."
  },
  {
    id: 4,
    question: "Which greening approach is most suitable for older buildings with limited structural capacity?",
    options: [
      "A. An intensive green roof with trees and deep soil",
      "B. A full rooftop garden with heavy planters across the entire roof",
      "C. Lightweight modular 'extensive' trays over selected areas",
      "D. A rooftop water feature or pool"
    ],
    correctAnswer: "C",
    explanation: "Modular extensive trays keep weight low while still delivering cooling and runoff benefits, making them ideal for older buildings with structural limitations."
  },
  {
    id: 5,
    question: "How can renters effectively advocate for rooftop/facade greening?",
    options: [
      "A. By planting on the roof without permission",
      "B. By waiting until the building is fully renovated",
      "C. By emailing random contractors to start work",
      "D. By submitting a proposal through the body/owners' corporation with visuals, a simple cost–benefit, and a maintenance plan"
    ],
    correctAnswer: "D",
    explanation: "Working through the owners' corporation with a clear, safe, funded proposal is the practical path for renters to advocate for greening projects."
  }
])

// 游戏状态
const currentQuestionIndex = ref(0)
const selectedAnswer = ref<string | null>(null)
const showResult = ref(false)
const isCorrect = ref(false)
const showExplanation = ref(false)

// 选择答案
const selectAnswer = (answer: string) => {
  selectedAnswer.value = answer
  showResult.value = true
  
  // 检查答案是否正确 - 提取选项字母（A、B、C、D）
  const currentQuestion = questions.value[currentQuestionIndex.value]
  const selectedLetter = answer.charAt(0) // 获取选项的第一个字符（A、B、C、D）
  isCorrect.value = selectedLetter === currentQuestion.correctAnswer
  
  // 显示解释
  setTimeout(() => {
    showExplanation.value = true
  }, 1000)
}

// 跳转到指定问题
const goToQuestion = (index: number) => {
  currentQuestionIndex.value = index
  selectedAnswer.value = null
  showResult.value = false
  isCorrect.value = false
  showExplanation.value = false
}

// 下一题
const nextQuestion = () => {
  if (currentQuestionIndex.value < questions.value.length - 1) {
    currentQuestionIndex.value++
    selectedAnswer.value = null
    showResult.value = false
    isCorrect.value = false
    showExplanation.value = false
  }
}

// 重新开始
const restartGame = () => {
  currentQuestionIndex.value = 0
  selectedAnswer.value = null
  showResult.value = false
  isCorrect.value = false
  showExplanation.value = false
}
</script>

<template>
  <div class="games">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-background">
        <div class="hero-pattern"></div>
        <div class="hero-overlay"></div>
      </div>
      
      <div class="hero-content">
        <h1 class="hero-title">
          Greening Awareness <span class="highlight">Quiz</span>
        </h1>
        <p class="hero-description">
          Learn about sustainability and green building through interactive games and educational activities.
        </p>
      </div>
    </section>

    <!-- Game Section -->
    <section class="game-section">
      <div class="container">
        <div class="game-container">
          <div class="game-header">
            <div class="progress">
              Question {{ currentQuestionIndex + 1 }} of {{ questions.length }}
            </div>
            <div class="question-navigation">
              <button 
                v-for="(question, index) in questions" 
                :key="question.id"
                class="question-nav-btn"
                :class="{ 'active': currentQuestionIndex === index }"
                @click="goToQuestion(index)"
                :disabled="showResult && !selectedAnswer"
              >
                {{ index + 1 }}
              </button>
            </div>
          </div>
          
          <div class="question-card">
            <div class="question-text">
              {{ questions[currentQuestionIndex].question }}
            </div>
            
            <div class="options-container">
              <button
                v-for="(option, index) in questions[currentQuestionIndex].options"
                :key="index"
                class="option-btn"
                :class="{
                  'selected': selectedAnswer === option,
                  'correct': showResult && option.charAt(0) === questions[currentQuestionIndex].correctAnswer,
                  'incorrect': showResult && selectedAnswer === option && option.charAt(0) !== questions[currentQuestionIndex].correctAnswer
                }"
                @click="selectAnswer(option)"
                :disabled="showResult"
              >
                {{ option }}
              </button>
            </div>
            
            <!-- Result Message -->
            <div v-if="showResult" class="result-message" :class="{ 'correct': isCorrect, 'incorrect': !isCorrect }">
              <div class="result-icon">
                {{ isCorrect ? '🎉' : '😔' }}
              </div>
              <div class="result-text">
                {{ isCorrect ? 'Bingo!' : 'Sorry, that\'s incorrect.' }}
              </div>
            </div>
            
            <!-- Explanation -->
            <div v-if="showExplanation" class="explanation">
              <h4>Explanation:</h4>
              <p>{{ questions[currentQuestionIndex].explanation }}</p>
            </div>
            
            <!-- Navigation Buttons -->
            <div v-if="showResult" class="game-navigation">
              <button v-if="currentQuestionIndex < questions.length - 1" @click="nextQuestion" class="nav-btn next-btn">
                Next Question
              </button>
              <button v-else @click="restartGame" class="nav-btn restart-btn">
                Restart Quiz
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.games {
  min-height: 100vh;
}

/* Hero Section */
.hero {
  position: relative;
  height: 60vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
  animation: float 20s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(1deg); }
}

.hero-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
}

.hero-content {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 800px;
  padding: 0 2rem;
  margin-top: 80px;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 800;
  color: white;
  margin-bottom: 1.5rem;
  line-height: 1.1;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.highlight {
  background: linear-gradient(45deg, #FF6B6B, #FFE66D);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-description {
  font-size: 1.3rem;
  color: rgba(255, 255, 255, 0.95);
  line-height: 1.6;
  max-width: 600px;
  margin: 0 auto;
}

/* Game Section */
.game-section {
  padding: 4rem 0;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
}

.container {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 2rem;
}

.game-container {
  background: white;
  border-radius: 20px;
  padding: 3rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.game-header {
  text-align: center;
  margin-bottom: 2rem;
}

.game-header h2 {
  font-size: 2.5rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.progress {
  font-size: 1.1rem;
  color: #6c757d;
  font-weight: 600;
  margin-bottom: 1rem;
}

.question-navigation {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 1rem;
}

.question-nav-btn {
  width: 40px;
  height: 40px;
  border: 2px solid #e9ecef;
  border-radius: 50%;
  background: white;
  color: #6c757d;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.question-nav-btn:hover:not(:disabled) {
  border-color: #667eea;
  color: #667eea;
  transform: translateY(-2px);
}

.question-nav-btn.active {
  background: #667eea;
  border-color: #667eea;
  color: white;
}

.question-nav-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.question-card {
  max-width: 600px;
  margin: 0 auto;
}

.question-text {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2c3e50;
  line-height: 1.6;
  margin-bottom: 2rem;
  text-align: center;
}

.options-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2rem;
}

.option-btn {
  background: #f8f9fa;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  padding: 1.5rem;
  font-size: 1rem;
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #495057;
  font-weight: 500;
}

.option-btn:hover:not(:disabled) {
  background: #e9ecef;
  border-color: #dee2e6;
  transform: translateY(-2px);
}

.option-btn.selected {
  background: #667eea;
  border-color: #667eea;
  color: white;
}

.option-btn.correct {
  background: #28a745;
  border-color: #28a745;
  color: white;
}

.option-btn.incorrect {
  background: #dc3545;
  border-color: #dc3545;
  color: white;
}

.option-btn:disabled {
  cursor: not-allowed;
}

.result-message {
  text-align: center;
  padding: 2rem;
  border-radius: 12px;
  margin-bottom: 2rem;
  animation: fadeInUp 0.5s ease;
}

.result-message.correct {
  background: rgba(40, 167, 69, 0.1);
  border: 2px solid #28a745;
}

.result-message.incorrect {
  background: rgba(220, 53, 69, 0.1);
  border: 2px solid #dc3545;
}

.result-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.result-text {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
}

.explanation {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 2rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.5s ease 0.2s both;
}

.explanation h4 {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.explanation p {
  font-size: 1rem;
  line-height: 1.6;
  color: #495057;
  margin: 0;
}

.game-navigation {
  text-align: center;
  animation: fadeInUp 0.5s ease 0.4s both;
}

.nav-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 1rem 2rem;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-description {
    font-size: 1.1rem;
  }
  
  .game-container {
    padding: 2rem;
  }
  
  .game-header h2 {
    font-size: 2rem;
  }
  
  .question-nav-btn {
    width: 35px;
    height: 35px;
    font-size: 0.9rem;
  }
  
  .question-text {
    font-size: 1.1rem;
  }
  
  .option-btn {
    padding: 1.2rem;
    font-size: 0.95rem;
  }
  
  .result-text {
    font-size: 1.3rem;
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: 2rem;
  }
  
  .hero-content {
    padding: 0 1rem;
  }
  
  .container {
    padding: 0 1rem;
  }
  
  .game-container {
    padding: 1.5rem;
  }
  
  .question-text {
    font-size: 1rem;
  }
  
  .option-btn {
    padding: 1rem;
    font-size: 0.9rem;
  }
}
</style> 