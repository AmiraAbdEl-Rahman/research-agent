## [DOC-1] التعلم المعزز (Reinforcement Learning)

التعلم المعزز هو أسلوب في التعلم الآلي يتعلم فيه وكيل (Agent) من خلال التفاعل مع بيئة (Environment)، فيختار أفعالًا ويحصل على مكافآت أو عقوبات بحسب نتيجة كل فعل. هدف الوكيل هو تعظيم مجموع المكافآت على المدى الطويل، وليس الفوز في خطوة واحدة فقط.

من أشهر تطبيقات التعلم المعزز: الألعاب مثل الشطرنج ولعبة Go، والروبوتات التي تتعلم المشي والإمساك بالأشياء، وأنظمة التوصية التي تتعلم من تفاعل المستخدم مع مرور الوقت. من تحديات التعلم المعزز أنه يحتاج إلى عدد كبير جدًا من المحاولات والتجارب قبل أن يصل إلى أداء جيد، كما أن تصميم دالة المكافأة نفسها مهمة صعبة وتؤثر مباشرة في سلوك الوكيل.

## [DOC-2] التوليد المعزز بالاسترجاع (RAG)

التوليد المعزز بالاسترجاع (Retrieval-Augmented Generation) هو أسلوب يدمج بين استرجاع المعلومات وتوليد النصوص. بدلًا من الاعتماد على ما حفظه النموذج اللغوي أثناء التدريب فقط، يسترجع النظام أولًا المستندات الأكثر صلة بالسؤال من قاعدة معرفية، ثم يمررها للنموذج ليكتب الإجابة مستندًا إليها.

من مميزات RAG أن الإجابات تكون محدثة وقابلة للتحقق من خلال الاستشهاد بالمصادر، كما يمكن تحديث المعرفة بإضافة مستندات جديدة دون إعادة تدريب النموذج. من عيوب RAG أن جودة الإجابة تعتمد على جودة الاسترجاع: إذا استرجع النظام مستندات غير ذات صلة، ستكون الإجابة ضعيفة حتى لو كان النموذج قويًا.

## [DOC-3] الضبط الدقيق (Fine-tuning)

الضبط الدقيق (Fine-tuning) هو إعادة تدريب نموذج لغوي جاهز على بيانات خاصة بمهمة أو مجال معين، فيتعلم النموذج أسلوب المجال ومصطلحاته. يستخدم الضبط الدقيق عندما نريد أن يتبنى النموذج سلوكًا ثابتًا، مثل كتابة التقارير بصيغة معينة أو الإجابة بأسلوب محدد.

الفرق بين الضبط الدقيق و RAG أن الضبط الدقيق يغير أوزان النموذج نفسه ويتطلب بيانات تدريب ووقتًا وحوسبة، بينما RAG يترك النموذج كما هو ويزوده بالمعلومة وقت السؤال. القاعدة العملية: استخدم RAG عندما تكون المعلومة متغيرة أو كثيرة، واستخدم الضبط الدقيق عندما تريد تغيير سلوك النموذج أو أسلوبه.

## [DOC-4] قواعد البيانات المتجهية (Vector Databases)

قواعد البيانات المتجهية هي أنظمة تخزن تمثيلات رقمية للنصوص تسمى التضمينات (Embeddings)، وتتيح البحث بالمعنى بدل البحث بالكلمات المطابقة حرفيًا. عندما تبحث عن "سيارة سريعة"، يجد النظام مستندات عن "مركبة عالية الأداء" لأن تضميناتهما قريبة في الفضاء المتجهي.

من أشهر قواعد البيانات المتجهية Qdrant و FAISS و Pinecone و Chroma. تستخدم قواعد البيانات المتجهية بكثرة في أنظمة RAG، حيث تخزن تضمينات المستندات ويسترجع منها النظام أقرب المستندات إلى سؤال المستخدم. جودة البحث تعتمد على نموذج التضمين المستخدم وعلى تقسيم المستندات إلى مقاطع مناسبة الحجم.

## [DOC-5] تطبيقات الذكاء الاصطناعي في التعليم

يستخدم الذكاء الاصطناعي في التعليم لتخصيص التعلم لكل طالب بحسب مستواه وسرعته، فتقترح الأنظمة تمارين أصعب للمتفوقين ومراجعة إضافية لمن يحتاجها. كما تساعد مساعدات المذاكرة الذكية الطلاب على فهم الدروس من خلال الإجابة عن أسئلتهم وشرح الأمثلة خطوة بخطوة.

من التحديات أن الاعتماد الكامل على المساعد الذكي قد يضعف التفكير المستقل لدى الطالب، كما أن دقة الإجابات ليست مضمونة مئة بالمئة، فيجب أن يتحقق الطالب من المعلومات المهمة. لذلك يوصى باستخدام الذكاء الاصطناعي كمساعد للمذاكرة وليس بديلًا عن الفهم والممارسة.

## [DOC-6] Reinforcement Learning

Reinforcement learning is a machine learning approach in which an agent learns by interacting with an environment: it chooses actions and receives rewards or penalties depending on the outcome of each action. The agent's goal is to maximize the total reward over the long term, not just to win a single step.

Famous applications of reinforcement learning include games such as chess and Go, robots that learn to walk and grasp objects, and recommendation systems that learn from user interaction over time. One challenge is that it needs a very large number of trials before reaching good performance, and designing the reward function itself is a hard task that directly affects the agent's behavior.

## [DOC-7] Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation (RAG) is an approach that combines information retrieval with text generation. Instead of relying only on what the language model memorized during training, the system first retrieves the documents most relevant to the question from a knowledge base, then passes them to the model to write the answer grounded in them.

The advantages of RAG are that answers stay up to date and can be verified through citations, and knowledge can be updated by adding new documents without retraining the model. The downside of RAG is that answer quality depends on retrieval quality: if the system retrieves irrelevant documents, the answer will be weak even if the model is strong.

## [DOC-8] Fine-tuning

Fine-tuning is retraining a ready-made language model on data specific to a task or domain, so the model learns the domain's style and terminology. Fine-tuning is used when we want the model to adopt consistent behavior, such as writing reports in a specific format or answering in a specific style.

The difference between fine-tuning and RAG is that fine-tuning changes the model's own weights and requires training data, time, and compute, while RAG leaves the model as it is and supplies it with information at question time. The practical rule: use RAG when the information is changing or large in volume, and use fine-tuning when you want to change the model's behavior or style.

## [DOC-9] Vector Databases

Vector databases are systems that store numeric representations of text called embeddings, and enable search by meaning instead of exact keyword matching. When you search for "fast car", the system finds documents about "high-performance vehicle" because their embeddings are close in the vector space.

Well-known vector databases include Qdrant, FAISS, Pinecone, and Chroma. Vector databases are widely used in RAG systems, where they store document embeddings and the system retrieves the documents closest to the user's question. Search quality depends on the embedding model used and on splitting documents into suitably sized chunks.

## [DOC-10] AI in Education

AI is used in education to personalize learning for each student according to their level and pace: systems suggest harder exercises for advanced students and extra review for those who need it. Smart study assistants also help students understand lessons by answering their questions and explaining examples step by step.

One challenge is that complete reliance on a smart assistant may weaken the student's independent thinking, and answer accuracy is not guaranteed one hundred percent, so students must verify important information. AI is therefore recommended as a study assistant, not a replacement for understanding and practice.
