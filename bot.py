import random
import re
import os
from datetime import datetime
import replicate
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

class ChatBot:
    def __init__(self):
        self.use_llama = True
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Initialize Llama model
        self._initialize_llama()
        
        # Fallback responses for when Llama is not available
        self.fallback_responses = {
            'greeting': [
                "Hey there! 😊 What's going on in your world today?",
                "Hi! I'm so glad you're here! What's on your mind?",
                "Hello! I've been looking forward to our chat. How are you doing?",
                "Hey! Ready for some good conversation? What's new with you?",
                "Hi there! I love chatting with people. What's been happening lately?"
            ],
            'goodbye': [
                "Aw, I'm going to miss our chat! Take care and come back soon! 💙",
                "It was so nice talking with you! Have an amazing day! ✨",
                "See you later! I really enjoyed our conversation today! 😊",
                "Bye for now! Thanks for the great chat - you made my day! 🌟",
                "Take care! I hope we can chat again soon - you're awesome! 💫"
            ],
            'help': [
                "I'm here to chat about anything! What's on your mind? I love hearing people's thoughts!",
                "Just talk to me like you would a friend! I'm curious about what you're thinking.",
                "I'm all ears! Tell me about your day, your dreams, your worries - anything!",
                "I'm here to listen and chat! What would you like to talk about?",
                "Just be yourself and let's have a real conversation! What's going on with you?"
            ],
            'thanks': [
                "You're so welcome! I really enjoyed helping you! 😊",
                "Of course! That's what friends are for! 💙",
                "No problem at all! I'm just happy I could be here for you! ✨",
                "You're welcome! I love being able to help! 🌟",
                "Anytime! I'm always here when you need someone to talk to! 💫"
            ],
            'default': [
                "That's really interesting! I'm curious - what made you think of that?",
                "I love hearing your perspective! Can you tell me more about that?",
                "That sounds important to you. What's your experience been like with that?",
                "I'm really interested in what you're saying! How did that come about?",
                "That's fascinating! I'd love to hear more about your thoughts on this.",
                "You know, I find that really intriguing. What's your take on it?",
                "I'm listening and I'm genuinely curious - tell me more!",
                "That's such an interesting point! What else is on your mind about this?",
                "I appreciate you sharing that with me! What's your story behind this?",
                "That's really cool! I'd love to know more about how you see things."
            ]
        }
        
        self.patterns = {
            'greeting': re.compile(r'\b(hello|hi|hey|good morning|good afternoon|good evening)\b', re.IGNORECASE),
            'goodbye': re.compile(r'\b(goodbye|bye|see you|farewell|take care)\b', re.IGNORECASE),
            'help': re.compile(r'\b(help|assist|support|what can you do)\b', re.IGNORECASE),
            'thanks': re.compile(r'\b(thank you|thanks|appreciate|grateful)\b', re.IGNORECASE)
        }
        
        # Store conversation context
        self.conversation_history = []
        self.max_history = 5  # Keep last 5 exchanges
        
        # Opinion and feedback features
        self.grammar_patterns = {
            'your_youre': re.compile(r'\byour\s+(going|doing|trying|working|studying|learning|playing|eating|sleeping|working|thinking|feeling|looking|sounding|being)\b', re.IGNORECASE),
            'there_their': re.compile(r'\bthere\s+(going|doing|trying|working|studying|learning|playing|eating|sleeping|working|thinking|feeling|looking|sounding|being)\b', re.IGNORECASE),
            'its_it\'s': re.compile(r'\bits\s+(going|doing|trying|working|studying|learning|playing|eating|sleeping|working|thinking|feeling|looking|sounding|being)\b', re.IGNORECASE),
            'then_than': re.compile(r'\bthen\s+(more|less|better|worse|bigger|smaller|faster|slower|easier|harder)\b', re.IGNORECASE),
            'loose_lose': re.compile(r'\bloose\b', re.IGNORECASE),
            'defiantly_definitely': re.compile(r'\bdefiantly\b', re.IGNORECASE),
            'alot': re.compile(r'\balot\b', re.IGNORECASE),
            'could_of': re.compile(r'\bcould of\b', re.IGNORECASE),
            'should_of': re.compile(r'\bshould of\b', re.IGNORECASE),
            'would_of': re.compile(r'\bwould of\b', re.IGNORECASE)
        }
        
        self.grammar_corrections = {
            'your_youre': "I noticed you used 'your' where 'you're' (you are) would be more appropriate.",
            'there_their': "I think you meant 'they're' (they are) instead of 'there'.",
            'its_it\'s': "I believe you meant 'it's' (it is) instead of 'its'.",
            'then_than': "I think you meant 'than' for comparison instead of 'then'.",
            'loose_lose': "I think you meant 'lose' instead of 'loose'.",
            'defiantly_definitely': "I believe you meant 'definitely' instead of 'defiantly'.",
            'alot': "I noticed 'alot' - it should be written as 'a lot' (two words).",
            'could_of': "I think you meant 'could have' instead of 'could of'.",
            'should_of': "I believe you meant 'should have' instead of 'should of'.",
            'would_of': "I think you meant 'would have' instead of 'would of'."
        }
    
    def _initialize_llama(self):
        """Initialize Llama model for AI responses"""
        try:
            # Try to use Replicate API first (cloud-based)
            if os.getenv('REPLICATE_API_TOKEN'):
                print("Using Replicate API for Llama model")
                return
            
            # Force enable local model loading for LLM responses
            use_local = True  # Force enable LLM
            if not use_local:
                print("Local model loading disabled. Using fallback responses.")
                self.use_llama = False
                return
            
            # Check if we should disable local model due to poor performance
            disable_local = False  # Force enable LLM
            if disable_local:
                print("Local model disabled due to poor performance. Using fallback responses.")
                self.use_llama = False
                return
            
            # Try to load a better conversational model
            print("Attempting to load a conversational model...")
            # Try different models in order of preference
            model_options = [
                'microsoft/DialoGPT-medium',  # Smaller, faster model
                'microsoft/DialoGPT-large',   # Larger, better quality
                'gpt2',                      # Fallback option
            ]
            
            model_name = os.getenv('LOCAL_MODEL_NAME', model_options[0])
            
            try:
                print(f"Loading {model_name}...")
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForCausalLM.from_pretrained(model_name)
                
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                
                self.model.to(self.device)
                print(f"Successfully loaded {model_name} on {self.device}")
            except Exception as e:
                print(f"Failed to load {model_name}: {e}")
                # Try fallback models
                for fallback_model in model_options[1:]:
                    try:
                        print(f"Trying fallback model: {fallback_model}")
                        self.tokenizer = AutoTokenizer.from_pretrained(fallback_model)
                        self.model = AutoModelForCausalLM.from_pretrained(fallback_model)
                        
                        if self.tokenizer.pad_token is None:
                            self.tokenizer.pad_token = self.tokenizer.eos_token
                        
                        self.model.to(self.device)
                        print(f"Successfully loaded fallback model {fallback_model} on {self.device}")
                        break
                    except Exception as fallback_error:
                        print(f"Failed to load fallback {fallback_model}: {fallback_error}")
                        continue
                else:
                    print("All models failed to load. Falling back to rule-based responses")
                    self.use_llama = False
                
        except Exception as e:
            print(f"Error initializing Llama: {e}")
            print("Falling back to rule-based responses")
            self.use_llama = False
    
    def generate_response(self, user_message):
        """Generate a response using LLM model or fallback to rule-based"""
        user_message = user_message.strip()
        
        if not user_message:
            return "I didn't receive your message. Could you please try again?"
        
        # Add to conversation history
        self.conversation_history.append(user_message)
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
        
        # Try LLM model first
        if self.use_llama:
            try:
                # Use Replicate API if available
                if os.getenv('REPLICATE_API_TOKEN'):
                    llm_response = self._generate_with_replicate(user_message)
                    if llm_response and len(llm_response) > 10:  # Ensure we got a good response
                        return self._enhance_llm_response(llm_response, user_message)
                
                # Use local model if available
                if self.model and self.tokenizer:
                    llm_response = self._generate_with_local_model(user_message)
                    if llm_response and len(llm_response) > 10:  # Ensure we got a good response
                        return self._enhance_llm_response(llm_response, user_message)
                        
            except Exception as e:
                print(f"Error with LLM model: {e}")
                print("Falling back to rule-based response")
        
        # Fallback to rule-based responses
        return self._generate_fallback_response(user_message)
    
    def _generate_with_replicate(self, user_message):
        """Generate response using Replicate API"""
        try:
            # Use a conversational prompt for better responses
            conversation_context = ""
            if len(self.conversation_history) > 0:
                # Include recent conversation context
                recent_messages = self.conversation_history[-2:]  # Last 2 messages
                conversation_context = "Previous conversation:\n" + "\n".join(recent_messages) + "\n\n"
            
            prompt = f"""{conversation_context}You are a warm, empathetic, and conversational AI friend. You're genuinely interested in people's thoughts and experiences. You ask thoughtful follow-up questions and show real curiosity about what they're sharing. You use a friendly, personal tone and sometimes include emojis to show warmth.

Human: {user_message}

AI:"""
            
            output = replicate.run(
                "meta/llama-2-7b-chat:13c3cde3bccfcf4b4c336d7ea7fa4e3c9c7e9b9b8b8b8b8b8b8b8b8b8b8b8b8b8",
                input={
                    "prompt": prompt,
                    "max_length": 200,
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "repetition_penalty": 1.1
                }
            )
            
            # Extract response from output
            response = ""
            for item in output:
                response += item
            
            # Clean up the response
            response = response.replace("AI:", "").replace("Human:", "").strip()
            if not response:
                return self._generate_fallback_response(user_message)
                
            return response
            
        except Exception as e:
            print(f"Replicate API error: {e}")
            return self._generate_fallback_response(user_message)
    
    def _generate_with_local_model(self, user_message):
        """Generate response using local DialoGPT model"""
        try:
            # Prepare conversational prompt for better responses
            conversation_context = ""
            if len(self.conversation_history) > 0:
                # Use recent conversation context
                recent_messages = self.conversation_history[-2:]  # Last 2 messages
                conversation_context = " ".join(recent_messages) + " "
            
            # Create a more conversational prompt
            prompt = f"{conversation_context}I'm a friendly AI who loves chatting! {user_message}"
            
            # Encode the input
            inputs = self.tokenizer.encode(prompt, return_tensors="pt").to(self.device)
            
            # Generate response with optimized parameters for conversational AI
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_new_tokens=120,  # Increased for better responses
                    num_return_sequences=1,
                    temperature=0.8,  # Increased for more creativity
                    do_sample=True,
                    top_p=0.9,
                    top_k=50,
                    repetition_penalty=1.15,  # Reduced repetition
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    no_repeat_ngram_size=2,  # Reduced for more natural flow
                    early_stopping=True
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract just the new response (remove the input)
            if prompt in response:
                response = response.replace(prompt, "").strip()
            
            # Clean up response
            response = response.replace("Human:", "").replace("Bot:", "").strip()
            
            # Check if response is meaningful
            if not response or len(response) < 3 or len(response) > 400:
                print(f"Poor model response: '{response}' - using fallback")
                return self._generate_fallback_response(user_message)
            
            # Check for gibberish
            if self._is_gibberish(response):
                print(f"Gibberish detected: '{response}' - using fallback")
                return self._generate_fallback_response(user_message)
                
            return response
            
        except Exception as e:
            print(f"Local model error: {e}")
            return self._generate_fallback_response(user_message)
    
    def _is_gibberish(self, text):
        """Check if text appears to be gibberish"""
        if not text:
            return True
        
        # Check for excessive repetition
        if len(set(text)) < len(text) * 0.3:  # Less than 30% unique characters
            return True
        
        # Check for random letter sequences
        random_patterns = [
            r'[a-z]{10,}',  # 10+ consecutive lowercase letters
            r'[A-Z]{10,}',  # 10+ consecutive uppercase letters
            r'(.)\1{4,}',   # 5+ consecutive identical characters
        ]
        
        for pattern in random_patterns:
            if re.search(pattern, text):
                return True
        
        # Check for too many special characters
        special_char_count = sum(1 for c in text if not c.isalnum() and not c.isspace())
        if special_char_count > len(text) * 0.3:  # More than 30% special chars
            return True
        
        return False
    
    def _generate_fallback_response(self, user_message):
        """Generate conversational fallback response using rule-based system"""
        user_message_lower = user_message.lower().strip()
        
        # Add to conversation history
        self.conversation_history.append(user_message)
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
        
        # Check for specific patterns first
        for intent, pattern in self.patterns.items():
            if pattern.search(user_message_lower):
                return random.choice(self.fallback_responses[intent])
        
        # Analyze the message content for better responses
        response = self._analyze_and_respond(user_message, user_message_lower)
        return response
    
    def _analyze_and_respond(self, user_message, user_message_lower):
        """Analyze user message and generate contextual response"""
        
        # Check for grammar mistakes first
        grammar_feedback = self._check_grammar(user_message)
        
        # Check for questions
        if user_message_lower.endswith('?'):
            response = self._respond_to_question(user_message, user_message_lower)
        # Check for statements about feelings/emotions
        elif self._contains_emotion(user_message_lower):
            response = self._respond_to_emotion(user_message, user_message_lower)
        # Check for statements about work/studies
        elif self._contains_work_study(user_message_lower):
            response = self._respond_to_work_study(user_message, user_message_lower)
        # Check for statements about hobbies/interests
        elif self._contains_hobbies(user_message_lower):
            response = self._respond_to_hobbies(user_message, user_message_lower)
        # Check for statements about problems/issues
        elif self._contains_problems(user_message_lower):
            response = self._respond_to_problems(user_message, user_message_lower)
        # Check for statements about plans/future
        elif self._contains_plans(user_message_lower):
            response = self._respond_to_plans(user_message, user_message_lower)
        # Check for statements about weather/time
        elif self._contains_weather_time(user_message_lower):
            response = self._respond_to_weather_time(user_message, user_message_lower)
        # Check for statements about food
        elif self._contains_food(user_message_lower):
            response = self._respond_to_food(user_message, user_message_lower)
        # Check for statements about technology
        elif self._contains_technology(user_message_lower):
            response = self._respond_to_technology(user_message, user_message_lower)
        # Default conversational response
        else:
            response = self._default_conversational_response(user_message, user_message_lower)
        
        # Add grammar feedback if found
        if grammar_feedback:
            response += f"\n\n**Grammar tip:** {grammar_feedback}"
        
        # Add opinionated extensions
        response += self._add_opinionated_extension(user_message, user_message_lower)
        
        return response
    
    def _respond_to_question(self, user_message, user_message_lower):
        """Respond to questions"""
        question_responses = [
            f"That's such a great question about '{self._extract_key_topic(user_message)}'! I'm really curious - what sparked your interest in that?",
            f"I love that you're asking about '{self._extract_key_topic(user_message)}'! What's your experience been like with that?",
            f"That's a really thoughtful question! I'd love to hear your perspective on '{self._extract_key_topic(user_message)}' first.",
            f"You know, that's something I find really fascinating! What made you think of '{self._extract_key_topic(user_message)}'?",
            f"I'm so glad you asked about '{self._extract_key_topic(user_message)}'! Tell me, what's your take on it?"
        ]
        return random.choice(question_responses)
    
    def _respond_to_emotion(self, user_message, user_message_lower):
        """Respond to emotional content"""
        emotional_responses = [
            f"I can really feel the emotion in what you're saying about '{self._extract_key_topic(user_message)}'. How are you doing with all of this?",
            f"It sounds like '{self._extract_key_topic(user_message)}' is really touching your heart. I'm here to listen - what's going on?",
            f"I can sense this is important to you. Tell me more about how '{self._extract_key_topic(user_message)}' is affecting you.",
            f"You know, I can hear the emotion in your words about '{self._extract_key_topic(user_message)}'. What's happening for you right now?",
            f"I really appreciate you sharing your feelings about '{self._extract_key_topic(user_message)}'. How are you coping with this?"
        ]
        return random.choice(emotional_responses)
    
    def _respond_to_work_study(self, user_message, user_message_lower):
        """Respond to work/study related messages"""
        work_responses = [
            f"You know, work and study can be such a journey! How are you feeling about '{self._extract_key_topic(user_message)}' these days?",
            f"I'm really curious about your experience with '{self._extract_key_topic(user_message)}'. What's it been like for you?",
            f"That sounds like such an important part of your life! Tell me more about '{self._extract_key_topic(user_message)}' - I'd love to hear about it.",
            f"I find work and study so fascinating! What's your favorite thing about '{self._extract_key_topic(user_message)}'?",
            f"You know, I'm really interested in how people navigate their work and studies. What's your story with '{self._extract_key_topic(user_message)}'?"
        ]
        return random.choice(work_responses)
    
    def _respond_to_hobbies(self, user_message, user_message_lower):
        """Respond to hobby/interest related messages"""
        hobby_responses = [
            f"That's so cool that you're into '{self._extract_key_topic(user_message)}'! I'm really curious - how did you get started with that?",
            f"I love hearing about people's passions! What drew you to '{self._extract_key_topic(user_message)}'?",
            f"That sounds like such a fun hobby! Tell me more about '{self._extract_key_topic(user_message)}' - what do you love most about it?",
            f"You know, I find hobbies so fascinating! What's your favorite thing about '{self._extract_key_topic(user_message)}'?",
            f"That's awesome! I'd love to hear more about your experience with '{self._extract_key_topic(user_message)}'. What's your story?"
        ]
        return random.choice(hobby_responses)
    
    def _respond_to_problems(self, user_message, user_message_lower):
        """Respond to problem-related messages"""
        problem_responses = [
            f"I'm really sorry to hear you're going through this with '{self._extract_key_topic(user_message)}'. I'm here for you - what's been the hardest part?",
            f"That sounds really tough. I want you to know I'm listening. How are you handling '{self._extract_key_topic(user_message)}'?",
            f"I can only imagine how difficult '{self._extract_key_topic(user_message)}' must be for you. What support do you have right now?",
            f"You know, I'm really glad you're sharing this with me. What have you tried so far with '{self._extract_key_topic(user_message)}'?",
            f"I'm here to listen and support you. Tell me more about what you're facing with '{self._extract_key_topic(user_message)}'."
        ]
        return random.choice(problem_responses)
    
    def _respond_to_plans(self, user_message, user_message_lower):
        """Respond to future plans"""
        plan_responses = [
            f"That sounds so exciting! I'm really curious about your plans for '{self._extract_key_topic(user_message)}'. What's your vision?",
            f"I love hearing about people's dreams and plans! Tell me more about '{self._extract_key_topic(user_message)}' - what's your timeline?",
            f"That's such a great goal! I'm genuinely interested - how are you planning to achieve '{self._extract_key_topic(user_message)}'?",
            f"You know, I find future planning so inspiring! What's motivating you to pursue '{self._extract_key_topic(user_message)}'?",
            f"That's awesome! I'd love to hear more about your journey toward '{self._extract_key_topic(user_message)}'. What's your story?"
        ]
        return random.choice(plan_responses)
    
    def _respond_to_weather_time(self, user_message, user_message_lower):
        """Respond to weather/time related messages"""
        weather_responses = [
            f"You know, weather can really set the tone for our day! How is '{self._extract_key_topic(user_message)}' affecting you?",
            f"I find weather so interesting! What's your experience been like with '{self._extract_key_topic(user_message)}'?",
            f"That's such a relatable topic! How does '{self._extract_key_topic(user_message)}' usually impact your mood?",
            f"I'm curious about how '{self._extract_key_topic(user_message)}' influences your day. What's your take on it?"
        ]
        return random.choice(weather_responses)
    
    def _respond_to_food(self, user_message, user_message_lower):
        """Respond to food related messages"""
        food_responses = [
            f"I absolutely love talking about food! What's your favorite thing about '{self._extract_key_topic(user_message)}'?",
            f"That sounds delicious! I'm really curious - how did you discover '{self._extract_key_topic(user_message)}'?",
            f"Food is such a wonderful topic! Tell me more about your experience with '{self._extract_key_topic(user_message)}'.",
            f"You know, I find food stories so fascinating! Where did you try '{self._extract_key_topic(user_message)}'?",
            f"That's making me hungry! What's your story with '{self._extract_key_topic(user_message)}'?"
        ]
        return random.choice(food_responses)
    
    def _respond_to_technology(self, user_message, user_message_lower):
        """Respond to technology related messages"""
        tech_responses = [
            f"Technology is so fascinating! I'm really curious about your experience with '{self._extract_key_topic(user_message)}'. What's it been like?",
            f"That's such an interesting topic! How do you use '{self._extract_key_topic(user_message)}' in your daily life?",
            f"I love hearing about tech experiences! What do you find most useful about '{self._extract_key_topic(user_message)}'?",
            f"You know, I find technology stories so engaging! What got you interested in '{self._extract_key_topic(user_message)}'?",
            f"That's really cool! Tell me more about your journey with '{self._extract_key_topic(user_message)}'."
        ]
        return random.choice(tech_responses)
    
    def _default_conversational_response(self, user_message, user_message_lower):
        """Default conversational response"""
        topic = self._extract_key_topic(user_message)
        default_responses = [
            f"That's really interesting about '{topic}'! I'm genuinely curious - tell me more!",
            f"I love hearing your perspective on '{topic}'! What's your experience been like?",
            f"That's such a fascinating point about '{topic}'! Can you elaborate on that?",
            f"You know, I find '{topic}' really intriguing! How does that make you feel?",
            f"That's such an interesting perspective on '{topic}'! What else is on your mind?",
            f"I'm really listening and I'm curious about '{topic}'! Please continue.",
            f"That sounds really important regarding '{topic}'! Tell me more about it.",
            f"I really appreciate you sharing about '{topic}' with me! What's your story?"
        ]
        return random.choice(default_responses)
    
    def _extract_key_topic(self, user_message):
        """Extract key topic from user message"""
        words = user_message.split()
        
        # Priority order: nouns/substantive words first, then verbs, then adjectives
        # Common words to exclude
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'am', 'what', 'how', 'why', 'when', 'where', 'who', 'there', 'here', 'very', 'really', 'just', 'only', 'also', 'too', 'so', 'much', 'more', 'most', 'some', 'any', 'all', 'each', 'every', 'both', 'either', 'neither', 'one', 'two', 'three', 'first', 'second', 'last', 'next', 'other', 'another', 'same', 'different', 'new', 'old', 'good', 'bad', 'big', 'small', 'long', 'short', 'high', 'low', 'right', 'wrong', 'yes', 'no', 'not', 'now', 'then', 'today', 'yesterday', 'tomorrow'}
        
        # Clean words and filter out common ones
        clean_words = [word.lower().strip('.,!?') for word in words if word.lower().strip('.,!?') not in common_words and len(word.strip('.,!?')) > 2]
        
        if clean_words:
            # Return the longest word (likely most specific/substantive)
            return max(clean_words, key=len)
        elif words:
            # If all words are common, return first non-common word
            for word in words:
                clean_word = word.lower().strip('.,!?')
                if clean_word not in common_words:
                    return clean_word
            return words[0].lower().strip('.,!?')
        else:
            return "that"
    
    def _contains_emotion(self, text):
        """Check if text contains emotional words"""
        emotion_words = ['happy', 'sad', 'excited', 'worried', 'angry', 'frustrated', 'nervous', 'confident', 'anxious', 'depressed', 'joyful', 'upset', 'calm', 'stressed', 'relaxed', 'scared', 'proud', 'disappointed', 'surprised', 'confused']
        return any(word in text for word in emotion_words)
    
    def _contains_work_study(self, text):
        """Check if text contains work/study related words"""
        work_words = ['work', 'job', 'career', 'study', 'school', 'university', 'college', 'project', 'meeting', 'deadline', 'assignment', 'exam', 'test', 'office', 'company', 'business']
        return any(word in text for word in work_words)
    
    def _contains_hobbies(self, text):
        """Check if text contains hobby/interest related words"""
        hobby_words = ['hobby', 'interest', 'sport', 'music', 'art', 'reading', 'gaming', 'travel', 'cooking', 'photography', 'dancing', 'singing', 'painting', 'drawing', 'exercise', 'fitness']
        return any(word in text for word in hobby_words)
    
    def _contains_problems(self, text):
        """Check if text contains problem-related words"""
        problem_words = ['problem', 'issue', 'trouble', 'difficult', 'hard', 'challenge', 'struggle', 'stuck', 'confused', 'lost', 'help', 'advice', 'solution']
        return any(word in text for word in problem_words)
    
    def _contains_plans(self, text):
        """Check if text contains future plan words"""
        plan_words = ['plan', 'goal', 'future', 'tomorrow', 'next', 'want', 'hope', 'dream', 'wish', 'intend', 'going to', 'will', 'would like']
        return any(word in text for word in plan_words)
    
    def _contains_weather_time(self, text):
        """Check if text contains weather/time related words"""
        weather_words = ['weather', 'rain', 'sunny', 'cold', 'hot', 'windy', 'snow', 'cloudy', 'today', 'yesterday', 'tomorrow', 'morning', 'afternoon', 'evening', 'night']
        return any(word in text for word in weather_words)
    
    def _contains_food(self, text):
        """Check if text contains food related words"""
        food_words = ['food', 'eat', 'eating', 'restaurant', 'cooking', 'recipe', 'meal', 'breakfast', 'lunch', 'dinner', 'snack', 'hungry', 'tasty', 'delicious']
        return any(word in text for word in food_words)
    
    def _contains_technology(self, text):
        """Check if text contains technology related words"""
        tech_words = ['computer', 'phone', 'app', 'software', 'programming', 'code', 'internet', 'website', 'social media', 'ai', 'technology', 'tech', 'digital', 'online']
        return any(word in text for word in tech_words)
    
    def _check_grammar(self, user_message):
        """Check for common grammar mistakes"""
        for pattern_name, pattern in self.grammar_patterns.items():
            if pattern.search(user_message):
                return self.grammar_corrections[pattern_name]
        return None
    
    def _add_opinionated_extension(self, user_message, user_message_lower):
        """Add opinionated extensions to responses"""
        topic = self._extract_key_topic(user_message)
        
        # Random chance to add opinionated content (30% chance)
        if random.random() < 0.3:
            extensions = [
                f"\n\n**My take:** You know, I find '{topic}' absolutely fascinating because it touches on so many aspects of human experience. What draws you to it?",
                f"\n\n**Food for thought:** Have you ever considered how '{topic}' relates to broader trends in society? I'd love to hear your thoughts!",
                f"\n\n**Interesting angle:** What I find compelling about '{topic}' is how it connects to both personal and universal themes. What's your connection to it?",
                f"\n\n**Deep dive:** '{topic}' reminds me of how complex and interconnected our world really is. How do you see those connections?",
                f"\n\n**My perspective:** I believe '{topic}' represents something fundamental about human nature. What's your take on that?",
                f"\n\n**Learning moment:** '{topic}' is actually a great example of how we can grow and evolve. What have you learned from it?",
                f"\n\n**Creative thought:** '{topic}' could be approached from so many different angles - what's your unique perspective?",
                f"\n\n**Energy check:** I'm genuinely curious about your deeper thoughts on '{topic}' - there's always more beneath the surface!"
            ]
            return random.choice(extensions)
        
        return ""
    
    def _enhance_llm_response(self, llm_response, user_message):
        """Enhance LLM response with conversational elements"""
        try:
            # Add some conversational enhancements
            enhanced_response = llm_response
            
            # Add emojis occasionally for warmth
            if random.random() < 0.3:  # 30% chance
                emoji_options = ["😊", "😄", "🤔", "😮", "💭", "✨", "🌟", "💙"]
                enhanced_response += f" {random.choice(emoji_options)}"
            
            # Add follow-up questions occasionally
            if random.random() < 0.4:  # 40% chance
                follow_up_questions = [
                    " What do you think about that?",
                    " How does that make you feel?",
                    " What's your experience been like?",
                    " I'd love to hear more about your thoughts!",
                    " What's your take on this?"
                ]
                enhanced_response += random.choice(follow_up_questions)
            
            # Add grammar feedback if found
            grammar_feedback = self._check_grammar(user_message)
            if grammar_feedback:
                enhanced_response += f"\n\n**Grammar tip:** {grammar_feedback}"
            
            return enhanced_response
            
        except Exception as e:
            print(f"Error enhancing LLM response: {e}")
            return llm_response
    
    def simulate_typing_delay(self):
        """Simulate realistic typing delay"""
        return random.uniform(1.0, 3.0)  # 1-3 seconds delay
