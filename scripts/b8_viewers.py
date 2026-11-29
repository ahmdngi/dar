#!/usr/bin/env python3
"""Build viewers batch 8: ka-rag, finetuned-mas, prompt-bigdata, prompt-reflective, spire, vibe-coding."""
import sys
sys.path.insert(0, "/root/git-repos-personal/dar/scripts")
from build_viewer import build

NOTE_EN = "Reference list is condensed to the works cited in this viewer; numbers match the original paper. See the original publication for the complete list."
NOTE_AR = "قائمة المراجع مختصرة للأعمال المقتبسة في هذا العارض؛ الأرقام مطابقة للورقة الأصلية. انظر المنشور الأصلي للقائمة الكاملة."
NOTE_EN_AD = "Reference list is condensed to selected works cited in this viewer; the original paper uses author–date citations. See the original publication for the complete list."
NOTE_AR_AD = "قائمة المراجع مختصرة لأعمال مختارة مقتبسة في هذا العارض؛ الورقة الأصلية تستخدم استشهادات المؤلف–السنة. انظر المنشور الأصلي للقائمة الكاملة."

def numbered(refs):
    return [(n, f"[{n}] " + t) for n, t in refs]

# ============ (1) ka-rag-applsci ============
meta1 = dict(
    title_en="KA-RAG: Integrating Knowledge Graphs and Agentic Retrieval-Augmented Generation for an Intelligent Educational Question-Answering Model",
    title_ar="KA-RAG: دمج الرسوم المعرفية والتوليد المعزز بالاسترجاع الوكيلي لنموذج تعليمي ذكي للإجابة عن الأسئلة",
    authors="Fangqun Gao, Shu Xu, Weiyan Hao, Tao Lu",
    venue="Applied Sciences, 2025, Vol. 15(23), 12547",
    doi="10.3390/app152312547",
    license="CC BY 4.0",
    keywords_en="RAG, knowledge graph, agentic retrieval, question answering, educational technology",
    keywords_ar="التوليد المعزز بالاسترجاع، الرسم المعرفي، الاسترجاع الوكيلي، الإجابة عن الأسئلة، تقنية تعليمية",
)
s1 = [
("Abstract", "الملخص",
 ["<p>Generative AI and large language models are reshaping intelligent educational systems, yet existing solutions suffer from unstructured resource organization, limited interpretability, and suboptimal retrieval precision. This study introduces KA-RAG, a course-oriented question-answering framework integrating a structured knowledge graph (KG) with an Agentic-RAG workflow (ToolPlanner controller, course KG, vector retrieval). On a graduate-level Pattern Recognition course, KA-RAG achieves 91.4% retrieval accuracy, 87.6% semantic consistency, and 2.8 s average latency, with user surveys showing gains in learning efficiency and satisfaction [1], [2], [17].</p>"],
 ["<p>يعيد الذكاء الاصطناعي التوليدي والنماذج اللغوية الكبيرة تشكيل أنظمة التعليم الذكية، لكن الحلول القائمة تعاني من تنظيم غير مهيكل للموارد ومحدودية قابلية التفسير ودقة استرجاع دون المثلى. تقدم هذه الدراسة KA-RAG، إطارًا للإجابة عن الأسئلة موجهًا للمقررات يدمج رسمًا معرفيًا (KG) مهيكلًا مع سير عمل RAG وكيلي (متحكم ToolPlanner ورسم معرفي للمقرر واسترجاع متجهي). وفي مقرر التعرف على الأنماط للدراسات العليا حقق النظام دقة استرجاع 91.4% واتساقًا دلاليًا 87.6% وزمن استجابة متوسط 2.8 ثانية، مع مكاسب في كفاءة التعلم والرضا وفق استطلاعات المستخدمين [1]، [2]، [17].</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>LLM-based tutors are displacing rule-driven systems through multi-step reasoning and tool use [1]–[5], but parametric knowledge is frozen at training time, causing hallucinations and outdated answers on knowledge-intensive educational queries [6]–[8]. Retrieval-Augmented Generation grounds generation in external evidence via a retriever R(q) and generator y = G(q, R(q)) [17]–[20], yet vector-only retrieval misses entity-level relations, producing redundancy and weak coherence across passages.</p>",
  "<p>Knowledge graphs encode entities and relations as triples with models such as TransE [23] and R-GCN [24], [25], representing course hierarchies and dependencies [26]–[30], but static KG topology responds poorly to open-ended queries. Agentic controllers (ReAct, Toolformer) that plan multi-step tool invocations [14] motivate the KA-RAG synthesis: an LLM controller (ToolPlanner) selecting retrieval tools and fusing dense semantic with symbolic relational evidence [15], [16]. Contributions span the unified architecture, the pedagogical KG schema, dynamic hybrid fusion, and empirical validation.</p>"],
 ["<p>تحل الدروس القائمة على النماذج اللغوية محل الأنظمة القواعدية عبر الاستدلال متعدد الخطوات واستخدام الأدوات [1]–[5]، لكن المعرفة البارامترية تتجمد عند التدريب مسببة هلوسات وإجابات متقادمة عن الاستعلامات التعليمية الكثيفة المعرفة [6]–[8]. يؤسس التوليد المعزز بالاسترجاع التوليد في أدلة خارجية عبر مسترجع R(q) ومولد y = G(q, R(q)) [17]–[20]، لكن الاسترجاع المتجهي وحده يفقد العلاقات على مستوى الكيانات منتجًا تكرارًا وضعف تماسك بين المقاطع.</p>",
  "<p>وترمز الرسوم المعرفية الكيانات والعلاقات كثلاثيات بنماذج مثل TransE [23] وR-GCN [24]، [25]، ممثلة التسلسلات الهرمية للمقررات واعتمادياتها [26]–[30]، لكن طوبولوجيا الرسم الساكنة تستجيب بصعوبة للاستعلامات المفتوحة. وتحفز المتحكمات الوكيلية (ReAct وToolformer) التي تخطط لاستدعاءات أدوات متعددة الخطوات [14] توليفة KA-RAG: متحكم لغوي (ToolPlanner) يختار أدوات الاسترجاع ويدمج الأدلة الدلالية الكثيفة مع العلائقية الرمزية [15]، [16]. وتمتد المساهمات من البنية الموحدة ومخطط الرسم البيداغوجي والدمج الهجين الديناميكي إلى التحقق التجريبي.</p>"]),
("2. Related Work", "2. الأعمال ذات الصلة",
 ["<p>RAG's dual-stage pipeline is extended by FiD [20] and RankRAG [21] with fusion-in-decoder attention, re-ranking, and long-context optimization [22]. KG embedding (TransE [23], R-GCN [24], [25]) plus educational KG applications [26]–[30] supply relational reasoning, while message-passing GNNs aggregate neighborhood semantics — complementary strengths the hybrid design combines.</p>"],
 ["<p>يوسع FiD [20] وRankRAG [21] خط أنابيب RAG ثنائي المرحلة بانتباه الدمج في فك التشفير وإعادة الترتيب وتحسين السياق الطويل [22]. ويوفر تضمين الرسم المعرفي (TransE [23] وR-GCN [24]، [25]) مع تطبيقاته التعليمية [26]–[30] استدلالًا علائقيًا، بينما تجمع الشبكات العصبية للرسوم دلالات الجوار — وهي نقاط قوة متكاملة يجمعها التصميم الهجين.</p>"]),
("3. Methods and Materials", "3. الطرق والمواد",
 ["<p>KA-RAG couples four subsystems: a responsive interface, the ToolPlanner agent controller for intent detection and tool selection [15], a course knowledge graph with pedagogically grounded entity schemas and multi-level relations, and a dense vector retriever. The hybrid fusion mechanism dynamically weights relational versus semantic relevance [16], and KG retrieval supports multi-hop paths (Course → Knowledge Point → Resources such as videos and papers).</p>"],
 ["<p>يجمع KA-RAG أربعة أنظمة فرعية: واجهة متجاوبة، ومتحكم ToolPlanner الوكيلي لكشف القصد واختيار الأدوات [15]، ورسم معرفي للمقرر بمخططات كيانات بيداغوجية وعلاقات متعددة المستويات، ومسترجع متجهي كثيف. وتوازن آلية الدمج الهجين ديناميكيًا بين الملاءمة العلائقية والدلالية [16]، ويدعم استرجاع الرسم مسارات متعددة القفزات (مقرر ← نقطة معرفية ← موارد كالفيديو والأوراق).</p>"]),
("4. Results", "4. النتائج",
 ["<p>Fifty course-specific questions with expert reference answers were evaluated by two subject-matter experts (disagreements resolved by discussion) on accuracy, three-level semantic consistency, explanatory clarity, latency, and student satisfaction. KA-RAG reaches 91.4% retrieval accuracy and 87.6% semantic consistency (fully + partially consistent) at 2.8 s mean latency, outperforming vector-only and KG-only variants in ablations.</p>",
  "<p>Surveyed students report significant improvements in learning efficiency and satisfaction, attributing gains to interpretable, context-aware responses that trace answers to course knowledge points and linked resources.</p>"],
 ["<p>قيّم خبيران خمسين سؤالًا خاصًا بالمقرر بإجابات مرجعية (حُسمت الخلافات بالنقاش) على الدقة والاتساق الدلالي ثلاثي المستويات والوضوح التفسيري وزمن الاستجابة ورضا الطلاب. بلغ KA-RAG دقة استرجاع 91.4% واتساقًا دلاليًا 87.6% (تام + جزئي) بزمن متوسط 2.8 ثانية، متفوقًا على متغيري المتجه وحده والرسم وحده في دراسات الاستئصال.</p>",
  "<p>وأبلغ الطلاب المستطلعون عن تحسن كبير في كفاءة التعلم والرضا، معزين المكاسب إلى إجابات قابلة للتفسير وواعية بالسياق تتعقب الإجابات إلى نقاط المعرفة والموارد المرتبطة.</p>"]),
("5. Practical Impact and Implications", "5. الأثر العملي والآثار",
 ["<p>By uniting symbolic graph reasoning with dense retrieval under agentic orchestration [14]–[16], KA-RAG offers a practical pathway toward knowledge-grounded tutoring: interpretable learning paths, reusable course KGs, and responsive QA suitable for real-time classroom use.</p>"],
 ["<p>بتوحيد الاستدلال الرمزي للرسوم مع الاسترجاع الكثيف تحت تنسيق وكيلي [14]–[16]، يقدم KA-RAG مسارًا عمليًا نحو تدريس مؤسس بالمعرفة: مسارات تعلم قابلة للتفسير ورسوم مقررات قابلة لإعادة الاستخدام وإجابة مناسبة للاستخدام الصفي الآني.</p>"]),
("6. Conclusions", "6. الاستنتاجات",
 ["<p>KA-RAG demonstrates that KG + Agentic-RAG integration substantially improves accuracy, consistency, latency, and satisfaction for course QA. Future work includes multi-course graphs, dynamic KG updates, and longitudinal learning-outcome studies.</p>"],
 ["<p>يُظهر KA-RAG أن دمج الرسم المعرفي مع RAG الوكيلي يحسن جوهريًا الدقة والاتساق وزمن الاستجابة والرضا للإجابة عن أسئلة المقررات. ويشمل العمل المستقبلي رسومًا متعددة المقررات وتحديثات ديناميكية ودراسات طولية لنتائج التعلم.</p>"]),
]
refs1 = [
 (1, "García-Méndez, S.; et al. A Review on the Use of Large Language Models as Virtual Tutors. <i>Sci. Educ.</i> <b>2025</b>, <i>34</i>, 877–892."),
 (2, "Shen, S. Application of Large Language Models in the Field of Education. <i>Theor. Nat. Sci.</i> <b>2024</b>, <i>34</i>, 1163."),
 (6, "Wang, T.; et al. LLM-Powered Multi-Agent Framework for Goal-Oriented Learning in Intelligent Tutoring Systems. <i>arXiv</i> <b>2025</b>, arXiv:2501.15749."),
 (14, "Agentic reasoning frameworks (ReAct, Toolformer): LLM controllers planning multi-step tool invocations."),
 (15, "ToolPlanner: LLM-based controller for query-intent detection, retrieval-tool selection, and evidence fusion."),
 (16, "Hybrid fusion strategy integrating dense semantic retrieval with symbolic relational cues."),
 (17, "RAG architecture: dual-stage retrieve-then-generate pipeline grounding LLM outputs in external evidence."),
 (20, "FiD: fusion-in-decoder attention for evidence aggregation."),
 (21, "RankRAG: contextual re-ranking for retrieval-augmented generation."),
 (23, "TransE: translating embeddings for knowledge-graph representation."),
 (24, "R-GCN: relational graph convolutional networks for symbolic structures."),
]
build("ka-rag-applsci", meta1, s1, numbered(refs1), NOTE_EN, NOTE_AR)

# ============ (2) finetuned-mas-applsci ============
meta2 = dict(
    title_en="A Fine-Tuned Multi-Agent Large Language Model Platform with Retrieval-Augmented Generation for Clinical Case Report Analysis",
    title_ar="منصة وكيلة متعددة الوكلاء مضبوطة بدقة مع التوليد المعزز بالاسترجاع لتحليل تقارير الحالات السريرية",
    authors="Mateusz Walo, Dariusz Majerek, Izolda Gorgol",
    venue="Applied Sciences, 2026, Vol. 16(22), 11184",
    doi="10.3390/app162211184",
    license="CC BY 4.0",
    keywords_en="multi-agent systems, fine-tuning, RAG, clinical case reports, QLoRA, LLM-as-a-judge",
    keywords_ar="أنظمة متعددة الوكلاء، الضبط الدقيق، التوليد المعزز بالاسترجاع، تقارير الحالات، QLoRA",
)
s2 = [
("Abstract", "الملخص",
 ["<p>A prototype for structured analysis of PubMed case-report titles, keywords, and abstracts combines domain fine-tuning, RAG, and five specialist-role agents with a synthesis agent. DeepSeek-R1-Distill-Qwen-7B was QLoRA fine-tuned on 8,999 reports with teacher-generated targets (retrieval index: 7,679 chunks from 13 medical sources). On 501 held-out reports, fine-tuning increased ROUGE-1 (+0.0253) and structural completeness (+0.0371), while mean BERTScore (+0.0035, 95% CI −0.0085 to +0.0153) is inconclusive; retrieval showed no clear benefit, the panel scored below a single structured agent, and a blinded audit found 20–24% of 1,941 statements unsupported or contradicted [1], [6], [7].</p>"],
 ["<p>يجمع نموذج أولي للتحليل المهيكل لعناوين تقارير الحالات في PubMed وكلماتها المفتاحية وملخصاتها بين الضبط الدقيق للمجال والتوليد المعزز بالاسترجاع وخمسة وكلاء بأدوار تخصصية مع وكيل تجميع. ضُبط DeepSeek-R1-Distill-Qwen-7B بتقنية QLoRA على 8,999 تقريرًا بأهداف مولدة من معلم (فهرس الاسترجاع: 7,679 مقطعًا من 13 مصدرًا طبيًا). وعلى 501 تقرير محجوز زاد الضبط ROUGE-1 (+0.0253) والاكتمال الهيكلي (+0.0371)، بينما متوسط BERTScore (+0.0035، بفاصل ثقة −0.0085 إلى +0.0153) غير حاسم؛ ولم يُظهر الاسترجاع فائدة واضحة، وسجلت اللجنة دون الوكيل المفرد المهيكل، ووجد تدقيق معمّى أن 20–24% من 1,941 عبارة غير مدعومة أو مناقضة [1]، [6]، [7].</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>Published case reports are a valuable but heterogeneous and fast-growing clinical knowledge source, and LLMs offer promising NLP capabilities for their analysis [1]. General-purpose models, however, may encode outdated guidance and generate unsupported content (hallucinations) without verifiable sources [6]; domain fine-tuning and RAG over an external knowledge base are complementary mitigations, though neither guarantees factual accuracy or clinical safety [7], [8].</p>",
  "<p>The prototype assigns general-practitioner, cardiologist, neurologist, psychologist, and surgeon roles to five agents sharing the fine-tuned model, consolidated by a synthesis agent for structured analysis and educational support — explicitly not autonomous diagnosis. Experiments isolate fine-tuning effects and compare single- versus multi-agent configurations with and without retrieval, including cost and source-fidelity audits [18], [19].</p>"],
 ["<p>تشكل تقارير الحالات المنشورة مصدرًا سريريًا قيمًا لكنه متغاير وسريع النمو، وتوفر النماذج اللغوية قدرات واعدة لمعالجتها [1]. لكن النماذج العامة قد ترمز إرشادات متقادمة وتولد محتوى غير مدعوم (هلوسات) دون مصادر قابلة للتحقق [6]؛ ويشكل الضبط الدقيق للمجال والتوليد المعزز بالاسترجاع على قاعدة خارجية تخفيفين متكاملين، دون أن يضمن أي منهما الدقة الواقعية أو السلامة السريرية [7]، [8].</p>",
  "<p>يُسند النموذج الأولي أدوار طبيب عام وقلبية وعصبية ونفسية وجراحة لخمسة وكلاء يتشاركون النموذج المضبوط، ويوحّدها وكيل تجميع للتحليل المهيكل والدعم التعليمي — وليس للتشخيص الذاتي صراحة. وتعزل التجارب آثار الضبط وتقارن إعدادات الوكيل المفرد ومتعدد الوكلاء مع الاسترجاع وبدونه، بما فيها الكلفة وتدقيق الوفاء للمصدر [18]، [19].</p>"]),
("2. Related Work", "2. الأعمال ذات الصلة",
 ["<p>Multi-agent clinical discussion is exemplified by MedAgents [18]; clinical RAG grounds responses in curated material [19]. Efficiency comes from LoRA adapters [20] with 4-bit QLoRA quantization [21] and teacher-student distillation [22]: here the student is DeepSeek-R1-Distill-Qwen-7B [23], [24], targets generated by DeepSeek-V3.2 [25], in a chain-of-thought lineage [26], with BGE sentence embeddings for retrieval [27].</p>"],
 ["<p>يمثل MedAgents [18] النقاش السريري متعدد الوكلاء؛ ويؤسس RAG السريري الإجابات في مواد منتقاة [19]. وتأتي الكفاءة من مهايئات LoRA [20] مع تكميم QLoRA رباعي البت [21] والتقطير من معلم إلى طالب [22]: فالطالب هنا DeepSeek-R1-Distill-Qwen-7B [23]، [24] والأهداف مولدة من DeepSeek-V3.2 [25] في سلالة سلاسل التفكير [26] مع تضمينات الجمل BGE للاسترجاع [27].</p>"]),
("3. Materials and Methods", "3. المواد والطرق",
 ["<p>Each agent receives the case description with shared retrieved context; the synthesis agent merges five specialist reports (the single-agent report requests five sections, the synthesis prompt four). After deduplication (1,247 removed), 9,999 reports were split by seed 42 into 8,999 training, 499 validation, and 501 test reports; inputs are title + keywords + abstract (mean test input 338 tokens), and teacher targets contain a reasoning trace plus five sections [25]–[27].</p>",
  "<p>Training uses QLoRA [21] on the chat template; retrieval draws 7,679 chunks from 13 medical sources. Scoring is symmetric final-answer-only with missing answers scored zero; a shared 1,024-token generation limit constrains component-level interpretation.</p>"],
 ["<p>يتلقى كل وكيل وصف الحالة مع سياق مسترجع مشترك؛ ويدمج وكيل التجميع خمسة تقارير تخصصية (يطلب تقرير الوكيل المفرد خمسة أقسام وموجه التجميع أربعة). وبعد إزالة التكرار (1,247) قُسمت 9,999 تقارير بالبذرة 42 إلى 8,999 للتدريب و499 للتحقق و501 للاختبار؛ والمدخلات عنوان + كلمات مفتاحية + ملخص (متوسط الاختبار 338 رمزًا)، والأهداف المعلمة تحوي أثر استدلال وخمسة أقسام [25]–[27].</p>",
  "<p>ويستخدم التدريب QLoRA [21] على قالب المحادثة؛ ويسحب الاسترجاع 7,679 مقطعًا من 13 مصدرًا طبيًا. والتقييم متماثل على الإجابة النهائية فقط مع تصفير الغائبة؛ ويقيد حد توليد مشترك (1,024 رمزًا) التفسير على مستوى المكونات.</p>"]),
("4. Results and Discussion", "4. النتائج والمناقشة",
 ["<p>Training loss fell 2.44 → ~1.45 and token accuracy rose 0.55 → 0.67 (optimization, not clinical generalization). Primary final-answer results (n = 501): ROUGE-1 +0.0253, ROUGE-L +0.0130, chrF++ +0.0147, structural completeness +0.0371 (0.4224 → 0.4595, heading presence) — intervals excluding zero — but BERTScore +0.0035 [−0.0085, +0.0153] and input-token overlap are inconclusive, so improvement is metric-dependent.</p>",
  "<p>Retrieval showed no clear benefit on reference metrics; the specialist panel scored below a single structured agent; full-platform versus model-alone results were mixed, at 11.7× tokens and 5.9× latency. A blinded LLM-as-a-judge audit of 1,941 statements found 20–24% unsupported or contradicted (24.5–28.5% among checkable factual statements); prompts did not require citations and none were observed.</p>"],
 ["<p>انخفضت خسارة التدريب 2.44 ← ~1.45 وارتفعت دقة الرموز 0.55 ← 0.67 (أمثلة لا تعميم سريري). النتائج الأولية (501): ROUGE-1 +0.0253 وROUGE-L +0.0130 وchrF++ +0.0147 والاكتمال الهيكلي +0.0371 (0.4224 ← 0.4595، حضور العناوين) — بفواصل تستبعد الصفر — لكن BERTScore +0.0035 [−0.0085، +0.0153] وتداخل الرموز غير حاسمين، فالتحسن معتمد على المقياس.</p>",
  "<p>ولم يُظهر الاسترجاع فائدة واضحة على مقاييس المرجع؛ وسجلت لجنة المختصين دون الوكيل المفرد المهيكل؛ وكانت نتائج المنصة الكاملة مقابل النموذج وحده مختلطة، بكلفة 11.7× رموز و5.9× زمن. ووجد تدقيق معمّى بنموذج-كحكم لـ1,941 عبارة أن 20–24% غير مدعومة أو مناقضة (24.5–28.5% بين العبارات الواقعية القابلة للفحص)؛ ولم تطلب الموجهات استشهادات ولم يُرصد أي منها.</p>"]),
("5. Conclusions", "5. الاستنتاجات",
 ["<p>The evaluated configurations concern reference similarity, format, and source agreement — not diagnostic accuracy or clinical safety. Fine-tuning helps surface form; retrieval and multi-agent orchestration show no measured final-answer benefit here, motivating citation-enforcing prompts, component-aware evaluation, and fidelity-first design before any clinical use.</p>"],
 ["<p>تتعلق الإعدادات المقيّمة بتشابه المرجع والتنسيق والاتفاق مع المصدر — لا بالدقة التشخيصية أو السلامة السريرية. يساعد الضبط الشكل السطحي؛ ولا يُظهر الاسترجاع والتنسيق متعدد الوكلاء فائدة مقاسة على الإجابة النهائية هنا، مما يوجب موجهات ملزمة بالاستشهاد وتقييمًا واعيًا بالمكونات وتصميمًا يضع الوفاء أولًا قبل أي استخدام سريري.</p>"]),
]
refs2 = [
 (1, "Vaswani, A.; et al. Attention is all you need. <i>Adv. Neural Inf. Process. Syst.</i> <b>2017</b>, <i>30</i>, 5998–6008."),
 (6, "Ji, Z.; et al. Survey of hallucination in natural language generation. <i>ACM Comput. Surv.</i> <b>2023</b>, <i>55</i>, 248."),
 (7, "Lewis, P.; et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. <i>Adv. Neural Inf. Process. Syst.</i> <b>2020</b>, <i>33</i>, 9459–9474."),
 (18, "MedAgents: multi-stage expert-role agent discussion resembling clinical consultation."),
 (19, "Retrieval-augmented clinical models grounding responses in curated medical material."),
 (20, "LoRA: low-rank adaptation training small adapter sets with frozen base weights."),
 (21, "QLoRA: LoRA with 4-bit quantization for reduced memory."),
 (22, "Knowledge distillation: training a smaller student from a larger teacher's outputs."),
 (23, "DeepSeek-R1-Distill-Qwen-7B: Qwen-based student distilled from DeepSeek-R1."),
 (25, "DeepSeek-V3.2 (via NVIDIA NIM): generator of structured reference answers and reasoning traces."),
 (26, "Chain-of-thought (CoT) approaches to teacher-generated reasoning."),
]
build("finetuned-mas-applsci", meta2, s2, numbered(refs2), NOTE_EN, NOTE_AR)

# ============ (3) prompt-bigdata-applsci ============
meta3 = dict(
    title_en="Prompt Engineering for Big Data Analysis Using Large Language Models: A Study for Smart Maintenance in Industry 4.0",
    title_ar="هندسة الموجهات لتحليل البيانات الضخمة بالنماذج اللغوية الكبيرة: دراسة للصيانة الذكية في الصناعة 4.0",
    authors="Leonel Patrício, Leonilde Varela",
    venue="Applied Sciences, 2026, Vol. 16(10), 4967",
    doi="10.3390/app16104967",
    license="CC BY 4.0",
    keywords_en="prompt engineering, big data, LLMs, Industry 4.0, smart maintenance, PRISMA",
    keywords_ar="هندسة الموجهات، البيانات الضخمة، النماذج اللغوية، الصناعة 4.0، الصيانة الذكية، PRISMA",
)
s3 = [
("Abstract", "الملخص",
 ["<p>Industrial systems generate large heterogeneous data volumes that remain underutilized under traditional analytics. This work runs a PRISMA systematic review of big-data + LLM integration, then proposes prompt engineering as the core mechanism converting industrial data into actionable information. A real-company case study comparing manual analysis with the proposed approach shows reduced analytical effort and faster insight generation, improving operational efficiency for smart-maintenance decisions [1], [4], [7].</p>"],
 ["<p>تولد الأنظمة الصناعية أحجامًا ضخمة متغايرة من البيانات تظل غير مستغلة في ظل التحليلات التقليدية. يجري هذا العمل مراجعة منهجية PRISMA لتكامل البيانات الضخمة والنماذج اللغوية، ثم يقترح هندسة الموجهات آلية جوهرية لتحويل البيانات الصناعية إلى معلومات قابلة للتنفيذ. وتُظهر دراسة حالة في شركة حقيقية تقارن التحليل اليدوي بالنهج المقترح خفض الجهد التحليلي وتسريع توليد الرؤى، محسنة الكفاءة التشغيلية لقرارات الصيانة الذكية [1]، [4]، [7].</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>Industry 4.0 fuses Big Data with LLMs to extract insight from complex datasets, making maintenance a decisive efficiency lever [1]. Yet maintenance data are locked behind specialized skills and rigid tools: logs, sensor streams, and reports resist intuitive querying. LLMs offer natural-language interpretation [2], and prompt engineering — careful input design for accurate, context-aware outputs — embeds human expertise into the AI interaction loop [3].</p>",
  "<p>Both fields are mature independently, but prompt engineering as a bridge between large-scale industrial data and intelligent smart-maintenance analysis is a significant literature gap [4]. Objective: develop and validate a unified, reproducible prompt + LLM workflow that cuts analysis time and improves maintenance decision-making, demonstrated in a real manufacturing case.</p>"],
 ["<p>تدمج الصناعة 4.0 البيانات الضخمة مع النماذج اللغوية لاستخلاص الرؤى من مجموعات معقدة، جاعلة الصيانة رافعة حاسمة للكفاءة [1]. لكن بيانات الصيانة حبيسة مهارات متخصصة وأدوات جامدة: فالسجلات وتدفقات الحساسات والتقارير تقاوم الاستعلام البديهي. وتوفر النماذج فهمًا بلغة طبيعية [2]، وتصميم المدخلات بعناية لإخراج دقيق واعٍ بالسياق — هندسة الموجهات — يضمّن الخبرة البشرية في حلقة التفاعل مع الذكاء [3].</p>",
  "<p>وكلا الميدانين ناضج مستقلًا، لكن هندسة الموجهات كجسر بين البيانات الصناعية الواسعة والتحليل الذكي للصيانة فجوة أدبية كبيرة [4]. والهدف: تطوير والتحقق من سير عمل موحد قابل لإعادة الإنتاج (موجهات + نماذج) يخفض زمن التحليل ويحسن قرارات الصيانة، مثبتًا في حالة تصنيعية حقيقية.</p>"]),
("2. State of the Art", "2. حالة الفن",
 ["<p>Smart maintenance shifts reactive/preventive regimes toward predictive and prescriptive strategies on sensor and enterprise data [2], [5], while Big Data's volume–velocity–variety overwhelms traditional management [7], [8]. LLM surveys record rapid capability growth and societal implications [4], and ensemble prompting work shows engineered prompts lifting analytical quality [9], [11] — jointly motivating a prompt-centric industrial analytics layer.</p>"],
 ["<p>تنقل الصيانة الذكية الأنظمة من التفاعلية والوقائية نحو التنبؤية والوصفية على بيانات الحساسات والأنظمة [2]، [5]، بينما يربك حجم البيانات وسرعتها وتنوعها الإدارة التقليدية [7]، [8]. وتسجل مسوحات النماذج نموًا سريعًا للقدرات وآثارًا مجتمعية [4]، وتُظهر أعمال الموجهات المجمعة رفع الموجهات المهندسة لجودة التحليل [9]، [11] — مما يبرر معًا طبقة تحليلات صناعية متمحورة على الموجهات.</p>"]),
("3. Methodology", "3. المنهجية",
 ["<p>A PRISMA-based systematic literature review maps the state of the art and gaps in big-data/LLM integration for maintenance: protocol-driven search, screening, and synthesis isolating where prompt engineering is studied as an operational bridge rather than a laboratory curiosity.</p>"],
 ["<p>ترسم مراجعة أدبية منهجية قائمة على PRISMA حالة الفن والفجوات في تكامل البيانات الضخمة والنماذج لخدمة الصيانة: بحث وب فرز وتوليف ببروتوكول يعزل أين تُدرس هندسة الموجهات كجسر تشغيلي لا فضول مختبري.</p>"]),
("4. Implementation and Integration", "4. التنفيذ والتكامل",
 ["<p>The proposed approach structures the workflow in phases: organize maintenance logs and production records into structured formats; develop standardized prompts for recurring-issue analysis, event summarization, and pattern detection; apply them through an LLM to auto-interpret data into equipment-performance summaries, frequent failure points, and preventive recommendations [3], [6].</p>"],
 ["<p>يهيكل النهج المقترح سير العمل في مراحل: تنظيم سجلات الصيانة وسجلات الإنتاج في صيغ مهيكلة؛ وتطوير موجهات معيارية لتحليل المشكلات المتكررة وتلخيص الأحداث وكشف الأنماط؛ وتطبيقها عبر نموذج لغوي للتفسير الآلي للبيانات إلى ملخصات أداء المعدات ونقاط الفشل المتكررة وتوصيات وقائية [3]، [6].</p>"]),
("5. Case Study", "5. دراسة الحالة",
 ["<p>Validation ran in a small family-owned Portuguese metalworking firm making custom components with manual processes and spreadsheet-based reactive maintenance driven by operator experience. Over four months the prompt-based integration ran alongside legacy processes: structured data organization, standardized prompts, and LLM-generated insights, enabling a gradual transition and direct traditional-versus-enhanced comparison.</p>"],
 ["<p>جرى التحقق في شركة برتغالية عائلية صغيرة للأشغال المعدنية تنتج مكونات مخصصة بعمليات يدوية وصيانة تفاعلية بالجداول بخبرة المشغلين. وعلى مدى أربعة أشهر عمل التكامل القائم على الموجهات جنبًا إلى جنب مع العمليات القديمة: تنظيم مهيكل للبيانات وموجهات معيارية ورؤى مولدة بالنموذج، مما أتاح انتقالًا تدريجيًا ومقارنة مباشرة بين التقليدي والمعزز.</p>"]),
("6. Results", "6. النتائج",
 ["<p>The structured comparison reports a significant reduction in analytical effort and in time-to-insight versus manual spreadsheet analysis, with faster problem identification, more efficient intervention scheduling, and structured, reusable knowledge extracted from previously inert data.</p>"],
 ["<p>يُظهر التقييم المقارن المهيكل خفضًا كبيرًا في الجهد التحليلي وزمن الوصول للرؤية مقابل تحليل الجداول اليدوي، مع أسرع في تحديد المشكلات وجدولة تدخلات أكفأ ومعرفة مهيكلة قابلة لإعادة الاستخدام مستخرجة من بيانات كانت خاملة.</p>"]),
("7. Discussion", "7. المناقشة",
 ["<p>Results position prompt engineering as an accessibility layer: decision-makers query maintenance reality in natural language instead of depending on scarce analytical specialists [3], [8]. Limits include single-site scope and model-dependence of outputs; governance of prompt libraries and validation of generated recommendations remain open operational questions.</p>"],
 ["<p>تضع النتائج هندسة الموجهات طبقة إتاحة: يستعلم صانعو القرار واقع الصيانة بلغة طبيعية بدل الاعتماد على مختصين نادرين [3]، [8]. وتشمل الحدود نطاق الموقع الواحد واعتماد المخرجات على النموذج؛ وتبقى حوكمة مكتبات الموجهات والتحقق من التوصيات المولدة مسألتين تشغيليتين مفتوحتين.</p>"]),
("8. Conclusions", "8. الاستنتاجات",
 ["<p>Rather than a new algorithm or model, the contribution is operational: a unified reproducible framework binding existing AI to industrial analytics, validated in production. Future work extends to multi-site studies, prompt-library governance, and tighter coupling with predictive-maintenance models [2], [5].</p>"],
 ["<p>فالمساهمة تشغيلية لا خوارزمية أو نموذج جديد: إطار موحد قابل لإعادة الإنتاج يربط الذكاء القائم بالتحليلات الصناعية، متحققًا في الإنتاج. ويمتد العمل المستقبلي لدراسات متعددة المواقع وحوكمة مكتبات الموجهات وربط أوثق مع نماذج الصيانة التنبؤية [2]، [5].</p>"]),
]
refs3 = [
 (1, "Zhong, R.Y.; et al. Intelligent manufacturing in the context of Industry 4.0: A review. <i>Engineering</i> <b>2017</b>, <i>3</i>, 616–630."),
 (2, "El Hammoumi, Z.; et al. Predictive Maintenance Approaches: A Systematic Literature Review. <i>Eng. Proc.</i> <b>2025</b>, <i>112</i>, 70."),
 (3, "Kazi, Z.; et al. Predicting pollutant values with linear regression in R. <i>Appl. Sci.</i> <b>2023</b>, <i>13</i>, 3617."),
 (4, "Sajjadi Mohammadabadi, S.M.; et al. A Survey of Large Language Models. <i>Electronics</i> <b>2025</b>, <i>14</i>, 3580."),
 (5, "Lee, J.; et al. A Cyber-Physical Systems Architecture for Industry 4.0-Based Manufacturing Systems. <i>Manuf. Lett.</i> <b>2015</b>, <i>3</i>, 18–23."),
 (7, "Jaskó, S.; Ruppert, T. The Future of Manufacturing and Industry 4.0. <i>Appl. Sci.</i> <b>2025</b>, <i>15</i>, 4655."),
 (8, "Wang, G.; et al. Big Data Analytics in Logistics and Supply Chain Management. <i>Int. J. Prod. Econ.</i> <b>2016</b>, <i>176</i>, 98–110."),
 (9, "Mienye, I.D.; Swart, T.G. Ensemble Large Language Models: A Survey. <i>Information</i> <b>2025</b>, <i>16</i>, 688."),
 (11, "Dhole, K.D.; Agichtein, E. GenQREnsemble: zero-shot LLM ensemble prompting for generative query reformulation. In <i>Proc. ECIR</i>, Glasgow, UK, 24–28 March 2024; pp. 326–335."),
]
build("prompt-bigdata-applsci", meta3, s3, numbered(refs3), NOTE_EN, NOTE_AR)

# ============ (4) prompt-reflective-electronics ============
meta4 = dict(
    title_en="Reconceptualizing Prompt Engineering as Reflective Professional Practice: A Framework for Teacher Development",
    title_ar="إعادة تصور هندسة الموجهات كممارسة مهنية تأملية: إطار لتطوير المعلمين",
    authors="Ioannis Dourvas, George Kokkonis, Sotirios Kontogiannis",
    venue="Electronics, 2026, Vol. 15(5), 930",
    doi="10.3390/electronics15050930",
    license="CC BY 4.0",
    keywords_en="prompt engineering, reflective practice, teacher development, AI-TPACK, instructional design",
    keywords_ar="هندسة الموجهات، الممارسة التأملية، تطوير المعلمين، AI-TPACK، التصميم التعليمي",
)
s4 = [
("Abstract", "الملخص",
 ["<p>Framing teachers as technology users needing technical training misses a key property of prompting: it externalizes pedagogical thinking, making AI interaction knowledge externalization. Through systematic conceptual analysis integrating Schön's reflective practice, Wiggins and McTighe's backward design, and Celik's AI-TPACK, this paper reconceptualizes prompt engineering as reflective professional practice and develops a seven-strategy Reflective Prompt Engineering (RPE) framework — an analytic lens yielding theory-derived hypotheses for future empirical validation, not verified outcomes [10]–[13].</p>"],
 ["<p>إن تأطير المعلمين كمستخدمي تقنية يحتاجون تدريبًا تقنيًا يغفل خاصية جوهرية للموجهات: أنها تُخرج التفكير البيداغوجي، جاعلة التفاعل مع الذكاء عملية إخراج للمعرفة. وبالتحليل المفاهيمي المنهجي الذي يدمج الممارسة التأملية لشون والتصميم العكسي لويغنز وماكتاي وAI-TPACK لسيليك، تعيد الورقة تصور هندسة الموجهات كممارسة مهنية تأملية وتطور إطارًا من سبع استراتيجيات (RPE) — عدسة تحليلية تنتج فرضيات مشتقة نظريًا للتحقق التجريبي المستقبلي لا نتائج مثبتة [10]–[13].</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>Generative AI has moved from automation to pedagogical co-design, with educators planning, generating content, and designing assessment through AI [1], [2]; UNESCO's AI competency framework structures expected teacher capabilities [3]. Yet discourse casts teachers as consumers adapting to systems [4], [5] rather than designers adapting systems to purpose — a distinction on which professional identity turns.</p>",
  "<p>Unlike fixed-option software, generative AI forces explicit externalization of domain expertise in nuanced language [6]; interaction becomes knowledge externalization in Nonaka's sense [7]. Quality of specification determines pedagogical effectiveness, elevating prompting from command-and-control to a human–computer interaction challenge with professional-development stakes.</p>"],
 ["<p>انتقل الذكاء التوليدي من الأتمتة إلى التصميم البيداغوجي المشترك، إذ يخطط المعلمون ويولدون المحتوى ويصممون التقييم عبر الذكاء [1]، [2]؛ ويهيكل إطار اليونسكو لكفاءات الذكاء قدرات المعلمين المتوقعة [3]. لكن الخطاب يصور المعلمين مستهلكين يتكيفون مع الأنظمة [4]، [5] لا مصممين يكيفون الأنظمة مع الغرض — وهو تمييز تنبني عليه الهوية المهنية.</p>",
  "<p>وخلافًا للبرمجيات ذات الخيارات الثابتة، يجبر الذكاء التوليدي على إخراج صريح للخبرة بلغة دقيقة [6]؛ فيصبح التفاعل إخراجًا للمعرفة بمعنى نوناكا [7]. وتحدد جودة التخصيص الفعالية البيداغوجية، مرتقية بالموجهات من الأوامر والتحكم إلى تحدٍّ للتفاعل الإنساني–الحاسوبي برهانات تطوير مهني.</p>"]),
("2. The Problem: Technical Skill Versus Professional Practice", "2. المشكلة: مهارة تقنية مقابل ممارسة مهنية",
 ["<p>Current guidance treats prompting as skill acquisition — Lo's CLEAR path for information literacy [4], Park's educator strategies [5] — despite calls to recognize it as foundational digital literacy and central pedagogical practice [8]. Tan et al.'s review of 95 studies finds only 35% addressing teacher professional development [9]: operational competence without metacognitive growth.</p>",
  "<p>The paradigm-shift table contrasts dimensions: technical skill vs. externalized pedagogical thinking; AI user vs. instructional designer; technical rationality vs. reflective practice [10]; one-time training vs. ongoing learning; output quality vs. professional growth; error correction vs. learning cycle [11]; AI operation vs. AI-TPACK integration [12].</p>"],
 ["<p>تعامل الإرشادات الحالية الموجهات كاكتساب مهارة — مسار CLEAR لمحو الأمية المعلوماتية [4] واستراتيجيات بارك للمعلمين [5] — رغم الدعوات للاعتراف بها كمحو أمية رقمية تأسيسية وممارسة بيداغوجية محورية [8]. وتجد مراجعة تان لـ95 دراسة أن 35% فقط تتناول التطوير المهني للمعلمين [9]: كفاءة تشغيلية دون نمو ما وراء معرفي.</p>",
  "<p>ويقابل جدول التحول النموذجي الأبعاد: مهارة تقنية مقابل تفكير بيداغوجي مُخرج؛ مستخدم ذكاء مقابل مصمم تعليمي؛ عقلانية تقنية مقابل ممارسة تأملية [10]؛ تدريب لمرة واحدة مقابل تعلم مستمر؛ جودة مخرجات مقابل نمو مهني؛ تصحيح أخطاء مقابل دورة تعلم [11]؛ تشغيل ذكاء مقابل تكامل AI-TPACK [12].</p>"]),
("3. Theoretical Synthesis", "3. التوليف النظري",
 ["<p>Three traditions fuse: Schön's reflective practitioner — tacit knowledge made visible and examinable through action [10]; Kolb's experiential learning cycle, where iteration is learning [11]; Wiggins and McTighe's backward design structuring decisions from outcomes [13]; all grounded in an AI-TPACK knowledge base extending Intelligent-TPACK [12]. Prompting becomes pedagogical externalization requiring integrated professional knowledge.</p>"],
 ["<p>تندمج ثلاثة تقاليد: الممارس التأملي لشون — المعرفة الضمنية تُجعل مرئية وقابلة للفحص عبر الفعل [10]؛ ودورة كولب للتعلم الخبراتي حيث التكرار تعلم [11]؛ والتصميم العكسي لويغنز وماكتاي المهيكل للقرارات من النواتج [13]؛ وكلها مؤسسة على قاعدة معرفية AI-TPACK تمتد من Intelligent-TPACK [12]. فتصبح الموجهات إخراجًا بيداغوجيًا يتطلب معرفة مهنية متكاملة.</p>"]),
("4. Conceptual Analysis Method", "4. منهج التحليل المفاهيمي",
 ["<p>Systematic conceptual analysis examines theoretical relations, exposes framework gaps, and proposes integrations [14] — the lineage of TPACK (2006) and AI-TPACK (2023), which established theory before empirical validation. Scope conditions and the seven-strategy derivation procedure are documented so the framework enables, rather than substitutes for, future empirical work.</p>"],
 ["<p>يفحص التحليل المفاهيمي المنهجي العلاقات النظرية ويكشف فجوات الأطر ويقترح تكاملات [14] — وهي سلالة TPACK (2006) وAI-TPACK (2023) اللذين أسسا النظرية قبل التحقق التجريبي. وتُوثق شروط النطاق وإجراء اشتقاق الاستراتيجيات السبع ليمكّن الإطار العمل التجريبي المستقبلي لا أن يحل محله.</p>"]),
("5. The RPE Framework: Seven Strategies", "5. إطار RPE: سبع استراتيجيات",
 ["<p>RPE strategies: (1) clarify learning outcomes; (2) provide learner context — externalize tacit student knowledge; (3) specify format and structure with assessment criteria; (4) define cognitive level; (5) include examples and constraints; (6) iterate and reflect — iteration as reflective cycle [11]; (7) share and collaborate. Each strategy is an analytic lens for rating prompting sophistication, from endpoint skill to professional practice.</p>"],
 ["<p>استراتيجيات RPE: (1) توضيح نواتج التعلم؛ (2) تقديم سياق المتعلمين — إخراج المعرفة الضمنية عن الطلاب؛ (3) تحديد الصيغة والبنية بمعايير التقييم؛ (4) تحديد المستوى المعرفي؛ (5) تضمين أمثلة وقيود؛ (6) التكرار والتأمل — التكرار كدورة تأملية [11]؛ (7) المشاركة والتعاون. وكل استراتيجية عدسة تحليلية لتقدير تطور الموجهات، من مهارة طرفية إلى ممارسة مهنية.</p>"]),
("6. Discussion", "6. المناقشة",
 ["<p>Contributions: identity repositioning (users → instructional designers), professional-development extension operationalizing UNESCO AI CFT's fifth aspect from individual learning to transformation [3], and a theoretical grounding for program design. Research questions ask how reconceptualization transforms roles, which foundations should inform frameworks, how prompting aligns with reflective theory, and what role it plays in development.</p>"],
 ["<p>المساهمات: إعادة تموضع الهوية (من مستخدمين إلى مصممي تعليم)، وتمديد التطوير المهني بتفعيل الجانب الخامس لإطار اليونسكو من التعلم الفردي إلى التحول [3]، وتأصيل نظري لتصميم البرامج. وتسأل أسئلة البحث كيف يحول إعادة التصور الأدوار، وأي أسس يجب أن توجه الأطر، وكيف تنسجم الموجهات مع النظرية التأملية، وما دورها في التطوير.</p>"]),
("7. Conclusions", "7. الاستنتاجات",
 ["<p>RPE offers a conceptual basis for shifting focus from technical training to professional growth, positioning educators as AI-assisted instructional designers. All propositions remain theory-derived hypotheses requiring empirical validation — the framework's honesty about its status is part of its contribution.</p>"],
 ["<p>يقدم RPE أساسًا مفاهيميًا لتحويل التركيز من التدريب التقني إلى النمو المهني، مموضعًا المعلمين كمصممي تعليم معززين بالذكاء. وتبقى كل القضايا فرضيات مشتقة نظريًا تتطلب تحققًا تجريبيًا — وصدق الإطار بشأن مكانته جزء من مساهمته.</p>"]),
]
refs4 = [
 (1, "Cukurova, M.; et al. Professional Development for Teachers in the Age of AI; European Schoolnet: Brussels, Belgium, 2024."),
 (2, "Tan, X.; et al. Artificial Intelligence in Teaching and Teacher Professional Development: A Systematic Review. <i>Comput. Educ. Artif. Intell.</i> <b>2025</b>, <i>8</i>, 100355."),
 (3, "Miao, F.; Cukurova, M. UNESCO AI Competency Framework for Teachers; UNESCO Publishing: Paris, France, 2024."),
 (4, "Lo, L.S. The CLEAR Path: A Framework for Enhancing Information Literacy through Prompt Engineering. <i>J. Acad. Librariansh.</i> <b>2023</b>, <i>49</i>, 102720."),
 (8, "Qian, Y. Prompt Engineering in Education: A Systematic Review. <i>J. Educ. Comput. Res.</i> <b>2025</b>, <i>63</i>, 1782–1818."),
 (9, "Tan et al.: only 35% of 95 reviewed studies address teacher professional development."),
 (10, "Schön, D.A. The Reflective Practitioner; Basic Books: New York, NY, USA, 1983."),
 (11, "Kolb, D.A. Experiential Learning; Prentice Hall: Englewood Cliffs, NJ, USA, 1984."),
 (12, "Celik, I. Towards Intelligent-TPACK. <i>Comput. Hum. Behav.</i> <b>2023</b>, <i>138</i>, 107468."),
 (13, "Wiggins, G.P.; McTighe, J. Understanding by Design; ASCD: Alexandria, VA, USA, 2005."),
 (14, "Jabareen, Y. Building a Conceptual Framework. <i>Int. J. Qual. Methods</i> <b>2009</b>, <i>8</i>, 49–62."),
]
build("prompt-reflective-electronics", meta4, s4, numbered(refs4), NOTE_EN, NOTE_AR)

# ============ (5) spire-protocol-applsci ============
meta5 = dict(
    title_en="SPIRE: A Systematic Protocol for Prompt Engineering Experiments in Information Extraction",
    title_ar="SPIRE: بروتوكول منهجي لتجارب هندسة الموجهات في استخراج المعلومات",
    authors="Pawel Weichbroth, Henryk Krawczyk",
    venue="Applied Sciences, 2026, Vol. 16(23), 11647",
    doi="10.3390/app162311647",
    license="CC BY 4.0",
    keywords_en="information extraction, experimental protocol, prompt engineering, reproducibility, LLMs",
    keywords_ar="استخراج المعلومات، بروتوكول تجريبي، هندسة الموجهات، قابلية إعادة الإنتاج، النماذج اللغوية",
)
s5 = [
("Abstract", "الملخص",
 ["<p>Prompt-strategy evaluation for information extraction (IE) remains ad hoc, lacking a consistent methodological framework. SPIRE (Systematic Protocol for Prompt Engineering Evaluation in IE) standardizes the full lifecycle — design, dataset preparation, Ground Truth construction, prompt design, model execution, output validation, quantitative evaluation, and reporting — through design principles, a layered architecture, and validation/evaluation procedures. A pilot extracting information from a single Polish criminal court judgment with six prompting strategies demonstrates domain-independent applicability [2], [13], [16].</p>"],
 ["<p>ما يزال تقييم استراتيجيات الموجهات لاستخراج المعلومات (IE) اعتباطيًا، مفتقرًا لإطار منهجي متسق. يوحّد SPIRE (البروتوكول المنهجي لتقييم هندسة الموجهات في استخراج المعلومات) دورة الحياة الكاملة — التصميم وإعداد البيانات وبناء الحقيقة المرجعية وتصميم الموجهات وتنفيذ النموذج والتحقق من المخرجات والتقييم الكمي والإبلاغ — عبر مبادئ تصميم وبنية طبقية وإجراءات تحقق وتقييم. ويوضح تطبيق تجريبي يستخرج المعلومات من حكم جنائي بولندي واحد بست استراتيجيات قابلية التطبيق المستقلة عن المجال [2]، [13]، [16].</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>Digitized contracts, judgments, statutes, and regulations form vast unstructured repositories where efficient access is a decision-making prerequisite [1]. IE — from case metadata and penalties to contractual clauses [5]–[7] — underpins retrieval, analytics, knowledge-graph construction, and decision support across business, healthcare, finance, law, and science [8]–[12]. LLMs generalize across IE tasks without per-task redesign [13]–[15], and prompt engineering enables rapid, low-cost adaptation [16], [17].</p>",
  "<p>Yet simultaneous variation of prompts, data, schemas, metrics, and model settings prevents attributing gains to the prompting strategy itself; heterogeneous annotation guidelines and incompatible schemas further erode comparability, and partial procedural descriptions block replication — acute problems where domain terminology and hierarchical semantics amplify small setting differences.</p>"],
 ["<p>تشكل العقود والأحكام والقوانين واللوائح المرقمنة مستودعات ضخمة غير مهيكلة يعد النفاذ الكفء إليها شرطًا لاتخاذ القرار [1]. ويدعم استخراج المعلومات — من بيانات القضايا والعقوبات إلى البنود التعاقدية [5]–[7] — الاسترجاع والتحليلات وبناء الرسوم المعرفية ودعم القرار عبر الأعمال والصحة والمال والقانون والعلوم [8]–[12]. وتعمم النماذج اللغوية عبر مهام الاستخراج دون إعادة تصميم لكل مهمة [13]–[15]، وتمكن هندسة الموجهات تكيفًا سريعًا منخفض الكلفة [16]، [17].</p>",
  "<p>لكن التباين المتزامن للموجهات والبيانات والمخططات والمقاييس وإعدادات النماذج يمنع عزو المكاسب لاستراتيجية الموجهات ذاتها؛ وتضعف إرشادات التحديد المتغايرة والمخططات غير المتوافقة قابلية المقارنة، وتمنع الأوصاف الإجرائية الجزئية التكرار — وهي مشكلات حادة حيث تضخم المصطلحات المجالية والدلالات الهرمية الفروق الصغيرة في الإعدادات.</p>"]),
("2. Design Principles and Architecture", "2. مبادئ التصميم والبنية",
 ["<p>Seven principles govern SPIRE: reproducibility via explicit datasets, prompts, configurations, and reporting [27], [28]; OFAT controlled variables — one factor varies at a time [29], [30]; model independence across LLM implementations [31], [32]; domain adaptability separating method from task [33], [34]; transparent structural validation before scoring [35], [36]; standardized evaluation on identical data, Ground Truth, and metrics [37], [38]; and complete standardized reporting [27], [39].</p>",
  "<p>These operationalize into layers: Experimental Design → Dataset → Ground Truth → Prompt → Model Execution → Validation → Evaluation → Reporting. Unlike operational layers, the principles are the conceptual foundation; each layer owns one methodological responsibility with specified handoffs (Figure 1, Table 2).</p>"],
 ["<p>تحكم SPIRE سبعة مبادئ: قابلية إعادة الإنتاج عبر بيانات وموجهات وإعدادات وإبلاغ صريحة [27]، [28]؛ وضبط المتغيرات OFAT — عامل واحد يتغير في كل مرة [29]، [30]؛ واستقلال النموذج عبر تنفيذات النماذج [31]، [32]؛ وقابلية التكيف المجالي بفصل المنهج عن المهمة [33]، [34]؛ والتحقق الهيكلي الشفاف قبل التقييم [35]، [36]؛ والتقييم المعياري على بيانات وحقيقة مرجعية ومقاييس متطابقة [37]، [38]؛ والإبلاغ المعياري الكامل [27]، [39].</p>",
  "<p>وتُفعّل هذه المبادئ في طبقات: التصميم التجريبي ← البيانات ← الحقيقة المرجعية ← الموجهات ← تنفيذ النموذج ← التحقق ← التقييم ← الإبلاغ. وخلافًا للطبقات التشغيلية، تشكل المبادئ الأساس المفاهيمي؛ وتملك كل طبقة مسؤولية منهجية واحدة بتسليمات محددة (الشكل 1، الجدول 2).</p>"]),
("3. Illustrative Use Case", "3. حالة الاستخدام التوضيحية",
 ["<p>The pilot applies every protocol stage to judgment J0001 (single Polish criminal court judgment): objective and variables per the Experimental Design Protocol, dataset preparation, annotation guidelines, Ground Truth under a predefined IE schema, six prompting strategies executed under identical visible model/interface settings, schema validation of outputs, quantitative evaluation against reference annotations, and Reporting-Protocol documentation. The goal is demonstrating systematic application — not crowning a best strategy or model.</p>"],
 ["<p>يطبق التطبيق التجريبي كل مراحل البروتوكول على الحكم J0001 (حكم جنائي بولندي واحد): الهدف والمتغيرات وفق بروتوكول التصميم، وإعداد البيانات، وإرشادات التحديد، والحقيقة المرجعية بمخطط استخراج محدد مسبقًا، وست استراتيجيات موجهات منفذة بإعدادات نموذج وواجهة مرئية متطابقة، والتحقق المخططي للمخرجات، والتقييم الكمي مقابل التحديدات المرجعية، والتوثيق وفق بروتوكول الإبلاغ. والهدف إظهار التطبيق المنهجي — لا تتويج أفضل استراتيجية أو نموذج.</p>"]),
("4. Discussion", "4. المناقشة",
 ["<p>By treating prompt engineering as a controlled experiment rather than an isolated prompt comparison, SPIRE isolates individual prompt modifications (OFAT [29], [30]) while documenting beyond-control variability. The protocol synthesizes dispersed reproducibility, benchmark, and survey guidance into one lifecycle covering preparation through reporting.</p>"],
 ["<p>بتعامل هندسة الموجهات كتجربة مضبوطة لا مقارنة موجهات معزولة، يعزل SPIRE تعديلات الموجهات الفردية (OFAT [29]، [30]) مع توثيق التباين الخارج عن السيطرة. ويجمّع البروتوكول الإرشادات المتناثرة لإعادة الإنتاج والمعايير والمسوحات في دورة حياة واحدة من الإعداد إلى الإبلاغ.</p>"]),
("5. Potential Applications and Conclusions", "5. التطبيقات المحتملة والاستنتاجات",
 ["<p>Though illustrated on legal IE [5]–[7], SPIRE is domain-independent: the same layers govern business, healthcare [9], finance [10], and scientific IE [12]. Four contributions result: the principle set, the layered architecture, the controlled modification protocol, and the model-independent reference implementation — a practical framework for comparable, replicable PE evaluation.</p>"],
 ["<p>ورغم التوضيح على الاستخراج القانوني [5]–[7]، فـ SPIRE مستقل عن المجال: فالطبقات نفسها تحكم الاستخراج في الأعمال والصحة [9] والمال [10] والأدبيات العلمية [12]. وتتمخض أربع مساهمات: مجموعة المبادئ والبنية الطبقية وبروتوكول التعديل المضبوط والتنفيذ المرجعي المستقل عن النموذج — إطار عملي لتقييم موجهات قابل للمقارنة والتكرار.</p>"]),
]
refs5 = [
 (1, "Terras, M. The rise of digitization. In <i>Digitisation Perspectives</i>; Sense Publishers: Rotterdam, The Netherlands, 2011; pp. 3–20."),
 (2, "Sarawagi, S. Information extraction. <i>Found. Trends Databases</i> <b>2008</b>, <i>1</i>, 261–377."),
 (5, "Jackson, P.; et al. Information extraction from case law and retrieval of prior cases. <i>Artif. Intell.</i> <b>2003</b>, <i>150</i>, 239–290."),
 (8, "Yang, Y.; et al. A survey of information extraction based on deep learning. <i>Appl. Sci.</i> <b>2022</b>, <i>12</i>, 9691."),
 (11, "Premasiri, D.; et al. Survey on legal information extraction. <i>Knowl. Inf. Syst.</i> <b>2025</b>, <i>67</i>, 11287–11358."),
 (13, "Naveed, H.; et al. A comprehensive overview of large language models. <i>ACM Trans. Intell. Syst. Technol.</i> <b>2025</b>, <i>16</i>, 1–72."),
 (16, "Prompt engineering as a practical methodology for IE with modern language models."),
 (27, "Reproducibility: explicit specification of datasets, prompts, model configuration, and evaluation procedures."),
 (29, "OFAT principle: only one experimental factor varies while all others remain fixed."),
 (31, "Model independence: methodology applicable across different LLM implementations."),
 (33, "Domain adaptability: separating methodological procedures from domain-specific tasks."),
 (35, "Transparent validation of structural correctness before quantitative evaluation."),
 (37, "Standardized evaluation: identical datasets, Ground Truth, metrics, and aggregation."),
]
build("spire-protocol-applsci", meta5, s5, numbered(refs5), NOTE_EN, NOTE_AR)

# ============ (6) vibe-coding-software ============
meta6 = dict(
    title_en="A Scoping Review of Vibe Coding and AI-Assisted Programming in University Computing Education",
    title_ar="مراجعة استكشافية لبرمجة الفايب والبرمجة المعززة بالذكاء في تعليم الحوسبة الجامعي",
    authors="Jing Tian",
    venue="AI Education, 2026, Vol. 2, 34",
    doi="10.3390/aieduc2040034",
    license="CC BY 4.0",
    keywords_en="vibe coding, AI-assisted coding, computing education, scoping review, assessment",
    keywords_ar="برمجة الفايب، البرمجة المعززة بالذكاء، تعليم الحوسبة، مراجعة استكشافية، التقييم",
)
s6 = [
("Abstract", "الملخص",
 ["<p>Generative AI coding tools — including the prompt-driven practice dubbed vibe coding — are spreading through university computing education, but evidence is scattered across heterogeneous designs and contexts. This PRISMA-guided scoping review synthesizes 37 studies (2022–July 2026) around five research questions on interaction patterns, learning outcomes, instructional strategies, assessment and integrity, and curriculum alignment. Students commonly use debugging-oriented prompts, common-case testing, and short edit–run cycles, with stronger performance tied to exploratory, evaluative interaction; emerging strategies include hint-based planning, adaptive scaffolding, dual-mode assignments, and process visibility (Fu et al., 2025; Karpathy, 2025).</p>"],
 ["<p>تنتشر أدوات البرمجة بالذكاء التوليدي — ومنها الممارسة الموجهة بالموجهات المسماة برمجة الفايب — في تعليم الحوسبة الجامعي، لكن الأدلة مبعثرة عبر تصاميم وسياقات متغايرة. تجمع هذه المراجعة الاستكشافية الموجهة بـ PRISMA بين 37 دراسة (2022–يوليو 2026) حول خمسة أسئلة بحثية عن أنماط التفاعل ونتائج التعلم واستراتيجيات التدريس والتقييم والنزاهة ومواءمة المناهج. ويشيع لدى الطلاب استخدام موجهات موجهة لتصحيح الأخطاء واختبار الحالات الشائعة ودورات تحرير–تشغيل قصيرة، مع ارتباط الأداء الأقوى بالتفاعل الاستكشافي التقييمي؛ وتشمل الاستراتيجيات الناشئة التخطيط بالتلميحات والسقالات التكيفية والواجبات ثنائية النمط ووضوح العملية (Fu وآخرون، 2025؛ Karpathy، 2025).</p>"]),
("1. Introduction", "1. المقدمة",
 ["<p>Foundation models now write fluent text, reason multi-step, and generate programs, creating teaching opportunities (Küchemann et al., 2025; Tian, 2026). Vibe coding — naming a February 2025 post by Andrej Karpathy (Karpathy, 2025) — has programmers describe intent in natural language while the model implements and debugs, departing fundamentally from local next-fragment code completion (Fu et al., 2025; Ng et al., 2025).</p>",
  "<p>Students increasingly use generative AI for coursework, raising questions the review systematizes: what interaction patterns dominate, what outcomes follow, which instructional strategies help, how assessment and integrity adapt, and how curricula align with professional practice in which specification, verification, and testing are emerging competencies.</p>"],
 ["<p>تكتب النماذج التأسيسية اليوم نصوصًا بليغة وتستدل متعدد الخطوات وتولد برامج، فاتحة فرصًا تعليمية (Küchemann وآخرون، 2025؛ Tian، 2026). وفي برمجة الفايب — المصطلح من منشور فبراير 2025 لأندريه كارباثي (Karpathy، 2025) — يصف المبرمج القصد بلغة طبيعية بينما ينفذ النموذج ويصحح، مفارقًا جوهريًا إكمال الشيفرة الموضعي للجزء التالي (Fu وآخرون، 2025؛ Ng وآخرون، 2025).</p>",
  "<p>ويستخدم الطلاب الذكاء التوليدي للمقررات بتزايد، مثيرين أسئلة تنظمها المراجعة: ما أنماط التفاعل السائدة، وما النتائج المترتبة، وأي استراتيجيات تدريسية تفيد، وكيف يتكيف التقييم والنزاهة، وكيف تتواءم المناهج مع ممارسة مهنية تصبح فيها المواصفة والتحقق والاختبار كفاءات ناشئة.</p>"]),
("2. Methods", "2. الطرق",
 ["<p>A PRISMA-guided scoping process (cf. PRISMA-ScR reporting standards) selected 37 studies published 2022–July 2026. Five research questions structure synthesis: student–AI interaction patterns; learning outcomes; task-level instructional strategies; assessment and academic integrity; and curriculum alignment with emerging professional practice (Chang et al., 2025; Gama et al., 2025).</p>"],
 ["<p>اختارت عملية استكشافية موجهة بـ PRISMA (بمعايير الإبلاغ PRISMA-ScR) 37 دراسة منشورة بين 2022 ويوليو 2026. وتهيكل خمسة أسئلة بحثية التوليف: أنماط تفاعل الطالب–الذكاء؛ ونتائج التعلم؛ واستراتيجيات التدريس على مستوى المهمة؛ والتقييم والنزاهة الأكاديمية؛ ومواءمة المناهج مع الممارسة المهنية الناشئة (Chang وآخرون، 2025؛ Gama وآخرون، 2025).</p>"]),
("3. Interaction Patterns and Outcomes", "3. أنماط التفاعل والنتائج",
 ["<p>Reviewed articles report debugging-oriented prompts, common-case testing, and short edit–run cycles as the modal student pattern; stronger performance associates with exploratory and evaluative moves — probing alternatives, verifying outputs, testing edge cases (Chou et al., 2026; Chen et al., 2026). Reported outcomes span conceptual learning, programming productivity, and affective benefits such as confidence and engagement (Bai et al., 2026; Cao, 2025).</p>"],
 ["<p>تُظهر المقالات المراجعة أن الموجهات الموجهة للتصحيح واختبار الحالات الشائعة ودورات التحرير–التشغيل القصيرة هي النمط الطلابي الغالب؛ ويرتبط الأداء الأقوى بالتحركات الاستكشافية التقييمية — سبر البدائل والتحقق من المخرجات واختبار الحالات الحدية (Chou وآخرون، 2026؛ Chen وآخرون، 2026). وتمتد النتائج المبلغة من التعلم المفاهيمي وإنتاجية البرمجة إلى فوائد وجدانية كالثقة والانخراط (Bai وآخرون، 2026؛ Cao، 2025).</p>"]),
("4. Instructional Strategies", "4. استراتيجيات التدريس",
 ["<p>Emerging strategies include planning-with-hints before generation, adaptive scaffolding of prompt-engineering skill (Bai et al., 2026), dual-mode assignments separating AI-assisted from unassisted demonstration of competence, and process visibility through coding-process visualizations supporting learning and integrity (Adhikari & Lamichhane, 2025; Al-Khalifa, 2026).</p>"],
 ["<p>تشمل الاستراتيجيات الناشئة التخطيط بالتلميحات قبل التوليد، والسقالات التكيفية لمهارة هندسة الموجهات (Bai وآخرون، 2026)، والواجبات ثنائية النمط الفاصلة بين إظهار الكفاءة المعزز بالذكاء وغير المعزز، ووضوح العملية عبر مرئيات عملية البرمجة الداعمة للتعلم والنزاهة (Adhikari وLamichhane، 2025؛ Al-Khalifa، 2026).</p>"]),
("5. Assessment, Integrity, and Curriculum", "5. التقييم والنزاهة والمناهج",
 ["<p>Assessment shifts from product-only grading toward process evidence, specification quality, verification, and critical evaluation of generated code; integrity regimes combine visualization, staged deliverables, and aligned policy (Bussari, 2025; De La Cruz et al., 2025). Curricula should treat AI-assisted programming as deliberate reasoning with responsible oversight — connecting coursework to industrial human–AI collaboration (Chang et al., 2025) — rather than accelerated generation.</p>"],
 ["<p>يتحول التقييم من تصحيح المنتج وحده نحو أدلة العملية وجودة المواصفة والتحقق والتقييم النقدي للشيفرة المولدة؛ وتجمع أنظمة النزاهة بين المرئيات والتسليمات المرحلية وسياسات مواءمة (Bussari، 2025؛ De La Cruz وآخرون، 2025). وينبغي للمناهج معاملة البرمجة المعززة بالذكاء كاستدلال متعمد برقابة مسؤولة — رابطة المقررات بالتعاون البشري–الذكي الصناعي (Chang وآخرون، 2025) — لا كتوليد متسارع.</p>"]),
("6. Conclusions", "6. الاستنتاجات",
 ["<p>Educational value depends less on tool access than on scaffolding, assessment, and connection to competencies in specification, verification, testing, and critical evaluation. Computing education should therefore design for deliberate reasoning and responsible oversight of AI-assisted programming.</p>"],
 ["<p>تعتمد القيمة التعليمية أقل على النفاذ للأدوات وأكثر على السقالات والتقييم والربط بكفاءات المواصفة والتحقق والاختبار والتقييم النقدي. وينبغي بالتالي لتعليم الحوسبة أن يصمم لاستدلال متعمد ورقابة مسؤولة على البرمجة المعززة بالذكاء.</p>"]),
]
refs6 = [
 (1, "Fu, Q.; et al. Large language models (LLMs) in programming learning. <i>IEEE Trans. Learn. Technol.</i> <b>2025</b>, <i>18</i>, 942–961."),
 (2, "Karpathy, A. Vibe coding (February 2025 post coining the term)."),
 (3, "Bai, S.; et al. Scaffolding strategies for prompt engineering skills. <i>Interact. Learn. Environ.</i> <b>2026</b>, 1–22."),
 (4, "Cao, H. AI-assisted programming instruction in higher education. In <i>Proc. Int. Conf. AI-Enabled Education</i>, 2025; pp. 159–166."),
 (5, "Chang, H.-F.; et al. Coding with AI: industrial practices to CS/SE education. <i>arXiv</i> <b>2025</b>, arXiv:2512.23982."),
 (6, "Chou, Y.-H.; et al. Building software by rolling the dice: a qualitative study of vibe coding. <i>Proc. ACM Softw. Eng.</i> <b>2026</b>, <i>3</i>(FSE), FSE077."),
 (7, "Chen, A.J.; et al. Vibe coding hackathon in programming education. <i>arXiv</i> <b>2026</b>, arXiv:2604.22747."),
 (8, "Gama, K.; et al. Novice programmer engagement with vibe coding. <i>arXiv</i> <b>2025</b>, arXiv:2512.02750."),
 (9, "Adhikari, B.; Lamichhane, N. Coding process visualizations for learning and integrity. In <i>World Congress CS/CE/AC</i>, 2025; CCIS Vol. 2261, pp. 275–282."),
 (10, "Bussari, S. Vibe coding: an AI-augmented flow paradigm. In <i>Int. Conf. Computer and Applications</i>, 2025; pp. 1–6."),
]
build("vibe-coding-software", meta6, s6, numbered(refs6), NOTE_EN_AD, NOTE_AR_AD)
print("BATCH 8 DONE")
