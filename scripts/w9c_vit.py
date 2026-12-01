#!/usr/bin/env python3
"""Wave 9c viewer 5/5: Vision Transformers for Image Classification: A Comparative Survey (Technologies 13(1) 32). Verbatim EN + direct AR."""
import sys
sys.path.insert(0, '/root/git-repos-personal/dar/scripts')
from build_viewer import build

NOTE_EN = "Reference list is condensed to the works cited in this viewer; numbers match the original paper. See the original publication for the complete list."
NOTE_AR = "قائمة المراجع مختصرة للأعمال المقتبسة في هذا العارض؛ الأرقام مطابقة للورقة الأصلية. انظر المنشور الأصلي للقائمة الكاملة."

meta = dict(
    title_en="Vision Transformers for Image Classification: A Comparative Survey",
    title_ar="محولات الرؤية لتصنيف الصور: مسح مقارن",
    authors="Yaoli Wang, Yaojun Deng, Yuanjin Zheng, Pratik Chattopadhyay, Lipo Wang",
    venue="Technologies, 2025, Vol. 13(1), 32",
    doi="10.3390/technologies13010032",
    license="CC BY 4.0",
)

s = [
("Abstract", "الملخص",
 ["<p>Transformers were initially introduced for natural language processing, leveraging the self-attention mechanism. They require minimal inductive biases in their design and can function effectively as set-based architectures. Additionally, transformers excel at capturing long-range dependencies and enabling parallel processing, which allows them to outperform traditional models, such as long short-term memory (LSTM) networks, on sequence-based tasks. In recent years, transformers have been widely adopted in computer vision, driving remarkable advancements in the field. Previous surveys have provided overviews of transformer applications across various computer vision tasks, such as object detection, activity recognition, and image enhancement. In this survey, we focus specifically on image classification. We begin with an introduction to the fundamental concepts of transformers and highlight the first successful Vision Transformer (ViT). Building on the ViT, we review subsequent improvements and optimizations introduced for image classification tasks. We then compare the strengths and limitations of these transformer-based models against classic convolutional neural networks (CNNs) through experiments. Finally, we explore key challenges and potential future directions for image classification transformers.</p>"],
 ["<p>قُدِّمت المحولات أوليًا لمعالجة اللغة الطبيعية، مستفيدة من آلية الانتباه الذاتي. وهي تتطلب تحيزات استقرائية دنيا في تصميمها ويمكن أن تعمل بفعالية كبنى قائمة على المجموعات. وبالإضافة إلى ذلك، تتفوق المحولات في التقاط التبعيات بعيدة المدى وتمكين المعالجة المتوازية، مما يتيح لها التفوق على النماذج التقليدية، كشبكات الذاكرة الطويلة قصيرة المدى (LSTM)، في المهام القائمة على التسلسل. وفي السنوات الأخيرة، اعتُمدت المحولات على نطاق واسع في الرؤية الحاسوبية، دافعة تقدمًا لافتًا في الميدان. وقدمت مسوح سابقة نظرات عامة على تطبيقات المحولات عبر مهام رؤية حاسوبية متنوعة، ككشف الأجسام وتمييز الأنشطة وتحسين الصور. وفي هذا المسح، نركز تحديدًا على تصنيف الصور. نبدأ بمقدمة للمفاهيم الأساسية للمحولات ونبرز أول محول رؤية (ViT) ناجح. وانطلاقًا من ViT، نستعرض التحسينات والأمثلات اللاحقة المقدمة لمهام تصنيف الصور. ثم نقارن نقاط قوة هذه النماذج القائمة على المحولات ومحدداتها مقابل شبكات الالتفاف العصبية الكلاسيكية (CNNs) عبر تجارب. وأخيرًا، نستكشف التحديات الرئيسية والاتجاهات المستقبلية المحتملة لمحولات تصنيف الصور.</p>"]),

("1. Introduction", "1. المقدمة",
 ["<p>Transformer [1] was originally introduced for Natural Language Processing (NLP) tasks, leveraging the self-attention mechanism to capture relationships within sequences. Models like BERT [2] and RoBERTa [3] demonstrated their effectiveness, inspiring their adoption in computer vision (CV) tasks, where they achieved notable success.</p>",
  "<p>Traditional convolutional neural networks (CNNs) served as the foundation for CV tasks, with their layered convolutional and pooling operations effectively extracting and modeling image features across multiple levels [4,5,6]. While initially integrated with CNN architectures [7], ViTs have evolved into standalone models, replacing convolutional layers with self-attention mechanisms.</p>"],
 ["<p>قُدِّم المحول [1] أصلًا لمهام معالجة اللغة الطبيعية (NLP)، مستفيدًا من آلية الانتباه الذاتي لالتقاط العلاقات داخل التسلسلات. وأظهرت نماذج كـ BERT [2] وRoBERTa [3] فعاليتها، ملهمة اعتمادها في مهام الرؤية الحاسوبية (CV)، حيث حققت نجاحًا لافتًا.</p>",
  "<p>وكانت شبكات الالتفاف العصبية التقليدية (CNNs) أساس مهام الرؤية الحاسوبية، إذ استخلصت عمليات الالتفاف والتجميع الطبقية ونمذجت سمات الصور بفعالية عبر مستويات متعددة [4،5،6]. وبينما دُمجت أوليًا مع بنى CNN [7]، تطورت محولات ViT إلى نماذج قائمة بذاتها، مستبدلة طبقات الالتفاف بآليات الانتباه الذاتي.</p>"]),

("2. ViT Concepts", "2. مفاهيم ViT",
 ["<p>The first key concept of transformer architectures is the self-attention mechanism [1]. It serves as a foundational layer in transformer network structures, designed to capture relationships between sequence elements (e.g., words in a sentence in NLP tasks). This mechanism can effectively attend to entire sequences and learn long-range dependencies.</p>",
  "<p>ViT [10] is a pure transformer designed specifically for image classification tasks. The ViT model closely follows the architecture of the original NLP transformer. Intuitively, a 2D input image can be represented, and in the initial step of the ViT model, the input image is reshaped into a sequence of N 2D patches. This reshaping step allows the ViT model to treat an image as a sequence input and leverage self-attention to extract relationships between patches.</p>"],
 ["<p>المفهوم الرئيسي الأول لبنى المحولات هو آلية الانتباه الذاتي [1]. وهي تعمل كطبقة تأسيسية في بنى شبكات المحولات، مصممة لالتقاط العلاقات بين عناصر التسلسل (كلمات الجملة في مهام اللغة مثلًا). ويمكن لهذه الآلية الانتباه بفعالية إلى تسلسلات كاملة وتعلم التبعيات بعيدة المدى.</p>",
  "<p>وViT [10] محول خالص مصمم تحديدًا لمهام تصنيف الصور. ويتبع نموذج ViT عن كثب بنية محول اللغة الأصلي. وحدسيًا، يمكن تمثيل صورة إدخال ثنائية الأبعاد، وفي الخطوة الأولى من نموذج ViT، يُعاد تشكيل صورة الإدخال إلى تسلسل من N رقعة ثنائية الأبعاد. وتتيح خطوة إعادة التشكيل هذه لنموذج ViT معاملة الصورة كمدخل تسلسلي والاستفادة من الانتباه الذاتي لاستخلاص العلاقات بين الرقع.</p>"]),

("3. Improved Models on Transformer", "3. نماذج محسنة على المحولات",
 ["<p>This section is dedicated to exploring the improved models of transformers in the context of image classification. We begin by introducing the baseline models, namely ViT-B and ViT-L, which have been the cornerstones in the evolution of ViTs. These models have demonstrated the potential of applying transformer architectures to image classification tasks, yet they also possess certain limitations that have spurred further research.</p>",
  "<p>Subsequently, we will present a comprehensive roadmap that outlines how various improved models have been developed to overcome these limitations. This will involve categorizing the improvement strategies into key areas such as enhancing data efficiency, integrating CNN concepts, designing lightweight architectures, deepening the transformer structure, and exploring novel attention mechanisms. Each of these directions represents a significant effort in the pursuit of more powerful and efficient image classification models.</p>"],
 ["<p>يُكرَّس هذا القسم لاستكشاف نماذج المحولات المحسنة في سياق تصنيف الصور. نبدأ بتقديم النماذج الأساسية، وهي ViT-B وViT-L، التي كانت حجر الزاوية في تطور محولات ViT. وقد أظهرت هذه النماذج إمكانات تطبيق بنى المحولات على مهام تصنيف الصور، لكنها تحمل أيضًا محددات معينة حفزت مزيدًا من البحث.</p>",
  "<p>وبعد ذلك، سنقدم خريطة طريق شاملة توضح كيف طُورت نماذج محسنة متنوعة للتغلب على هذه المحددات. وسيشمل ذلك تصنيف استراتيجيات التحسين إلى مجالات رئيسية كتحسين كفاءة البيانات ودمج مفاهيم CNN وتصميم بنى خفيفة وتعميق بنية المحول واستكشاف آليات انتباه جديدة. ويمثل كل اتجاه من هذه الاتجاهات جهدًا كبيرًا في السعي لنماذج تصنيف صور أقوى وأكفأ.</p>"]),

("4. Comparisons", "4. المقارنات",
 ["<p>In this section, we compare the introduced ViT models from Section 3 with some representative CNN models.</p>",
  "<p>In Table 1, we highlight models specifically designed for relatively small datasets, such as CIFAR-10 and CIFAR-100 [91]. Both datasets contain 60,000 images and are frequently used as benchmarks for image classification tasks. The results illustrate the potential of applying lightweight ViT models on smaller datasets for specific classification tasks without requiring extensive pre-training on large image datasets.</p>"],
 ["<p>في هذا القسم، نقارن نماذج ViT المقدمة من القسم 3 مع بعض نماذج CNN الممثلة.</p>",
  "<p>وفي الجدول 1، نبرز نماذج مصممة تحديدًا لمجموعات بيانات صغيرة نسبيًا، كـ CIFAR-10 وCIFAR-100 [91]. وتحوي كلتا المجموعتين 60,000 صورة وتُستخدمان كثيرًا كمعايير لمهام تصنيف الصور. وتوضح النتائج إمكانات تطبيق نماذج ViT خفيفة على مجموعات بيانات أصغر لمهام تصنيف محددة دون الحاجة إلى تدريب مسبق موسع على مجموعات صور ضخمة.</p>"]),

("5. Conclusions and Discussions", "5. الاستنتاجات والمناقشات",
 ["<p>Although CV transformer models have demonstrated significant potential in image classification tasks using standard benchmark datasets such as ImageNet and CIFAR, their application to domain-specific tasks, such as medical imaging or traffic analysis, remains limited. A key challenge is the lack of inductive bias [10], which makes transformers heavily reliant on large, specific datasets. This reliance restricts their effectiveness in smaller, domain-specific datasets. Limitations in generalization and robustness remain open challenges for future research.</p>",
  "<p>One promising direction is the integration of convolutional operations within transformer architectures. Models such as CCT [69] and NesT [78] demonstrated significant improvements by incorporating convolution-based tokenization instead of simple image patch division. Lastly, image–text training paradigms hold great potential. Models such as CLIP [101] and Frozen Pretrained Transformer (FPT) [102] leverage large-scale natural language datasets to improve visual representations.</p>"],
 ["<p>ورغم أن نماذج محولات الرؤية الحاسوبية أظهرت إمكانات كبيرة في مهام تصنيف الصور باستخدام مجموعات معايير قياسية كـ ImageNet وCIFAR، ما يزال تطبيقها على مهام خاصة بالمجالات، كالتصوير الطبي أو تحليل الحركة، محدودًا. والتحدي الرئيسي هو غياب التحيز الاستقرائي [10]، الذي يجعل المحولات معتمدة بشدة على مجموعات بيانات ضخمة محددة. ويقيد هذا الاعتماد فعاليتها في مجموعات البيانات الأصغر الخاصة بالمجالات. وتبقى محددات التعميم والمتانة تحديات مفتوحة للبحث المستقبلي.</p>",
  "<p>ومن الاتجاهات الواعدة دمج العمليات الالتفافية داخل بنى المحولات. فقد أظهرت نماذج كـ CCT [69] وNesT [78] تحسينات كبيرة بدمج الترميز القائم على الالتفاف بدل تقسيم رقع الصور البسيط. وأخيرًا، تحمل نماذج التدريب صورة–نص إمكانات عظيمة. فتستفيد نماذج كـ CLIP [101] والمحول المجمد مسبق التدريب (FPT) [102] من مجموعات بيانات لغوية طبيعية ضخمة لتحسين التمثيلات البصرية.</p>"]),

]

refs = [
(1, "Vaswani, A.; Shazeer, N.; Parmar, N.; Uszkoreit, J.; Jones, L.; Gomez, A.N.; Kaiser, L.; Polosukhin, I. Attention is all you need. arXiv 2017, arXiv:1706.03762."),
(2, "Devlin, J.; Chang, M.W.; Lee, K.; Toutanova, K. Bert: Pre-training of deep bidirectional transformers for language understanding. arXiv 2018, arXiv:1810.04805."),
(4, "He, K.; Zhang, X.; Ren, S.; Sun, J. Deep Residual Learning for Image Recognition. In Proceedings of CVPR, Las Vegas, NV, USA, 27–30 June 2016."),
(5, "He, K.; Zhang, X.; Ren, S.; Sun, J. Identity mappings in deep residual networks. In Proceedings of ECCV, Amsterdam, The Netherlands, 11–14 October 2016; pp. 630–645."),
(6, "Tan, M.; Le, Q. Efficientnet: Rethinking model scaling for convolutional neural networks. In Proceedings of ICML, Long Beach, CA, USA, 9–15 June 2019; pp. 6105–6114."),
(8, "Khan, S.; Naseer, M.; Hayat, M.; Zamir, S.W.; Khan, F.S.; Shah, M. Transformers in Vision: A Survey. arXiv 2021, arXiv:2101.01169."),
(9, "Han, K.; Wang, Y.; Chen, H.; Chen, X.; Guo, J.; Liu, Z.; Tang, Y.; Xiao, A.; Xu, C.; Xu, Y.; et al. A Survey on Visual Transformer. arXiv 2020, arXiv:2012.12556."),
(10, "Dosovitskiy, A.; Beyer, L.; Kolesnikov, A.; Weissenborn, D.; Zhai, X.; Unterthiner, T.; Dehghani, M.; Minderer, M.; Heigold, G.; Gelly, S.; et al. An image is worth 16x16 words: Transformers for image recognition at scale. arXiv 2020, arXiv:2010.11929."),
(11, "Touvron, H.; Cord, M.; Douze, M.; Massa, F.; Sablayrolles, A.; Jegou, H. Training data-efficient image transformers and distillation through attention. arXiv 2020, arXiv:2012.12877."),
(17, "Mauricio, J.; Domingues, I.; Bernardino, J. Comparing vision transformers and convolutional neural networks for image classification: A literature review. <em>Appl. Sci.</em> 2023, 13, 5521."),
(19, "Kolesnikov, A.; Beyer, L.; Zhai, X.; Puigcerver, J.; Yung, J.; Gelly, S.; Houlsby, N. Big transfer (bit): General visual representation learning. arXiv 2019, arXiv:1912.11370."),
(40, "Deng, J.; Dong, W.; Socher, R.; Li, L.J.; Li, K.; Fei-Fei, L. ImageNet: A large-scale hierarchical image database. In Proceedings of CVPR 2009, Miami, FL, USA, 20–25 June 2009; pp. 248–255."),
(41, "Sun, C.; Shrivastava, A.; Singh, S.; Gupta, A. Revisiting Unreasonable Effectiveness of Data in Deep Learning Era. In Proceedings of ICCV, Venice, Italy, 22–29 October 2017."),
(68, "Graham, B.; El-Nouby, A.; Touvron, H.; Stock, P.; Joulin, A.; Jegou, H.; Douze, M. LeViT: A Vision Transformer in ConvNet's Clothing for Faster Inference. arXiv 2021, arXiv:2104.01136."),
(69, "Hassani, A.; Walton, S.; Shah, N.; Abuduweili, A.; Li, J.; Shi, H. Escaping the Big Data Paradigm with Compact Transformers. arXiv 2021, arXiv:2104.05704."),
(78, "Zhang, Z.; Zhang, H.; Zhao, L.; Chen, T.; Pfister, T. Aggregating Nested Transformers. arXiv 2021, arXiv:2105.12723."),
(91, "Krizhevsky, A. Learning Multiple Layers of Features from Tiny Images. 2009."),
(98, "Shen, S.; Yao, Z.; Gholami, A.; Mahoney, M.; Keutzer, K. PowerNorm: Rethinking Batch Normalization in Transformers. In Proceedings of ICML, Online, 13–18 July 2020; Volume 119, pp. 8741–8751."),
(100, "Wang, H.; Wu, Z.; Liu, Z.; Cai, H.; Zhu, L.; Gan, C.; Han, S. Hat: Hardware-aware transformers for efficient natural language processing. arXiv 2020, arXiv:2005.14187."),
(101, "Radford, A.; Kim, J.W.; Hallacy, C.; Ramesh, A.; Goh, G.; Agarwal, S.; Sastry, G.; Askell, A.; Mishkin, P.; Clark, J.; et al. Learning Transferable Visual Models From Natural Language Supervision. arXiv 2021, arXiv:2103.00020."),
(102, "Lu, K.; Grover, A.; Abbeel, P.; Mordatch, I. Pretrained Transformers as Universal Computation Engines. arXiv 2021, arXiv:2103.05247."),
(103, "Srinivasan, K.; Raman, K.; Chen, J.; Bendersky, M.; Najork, M. WIT: Wikipedia-based Image Text Dataset for Multimodal Multilingual Machine Learning. arXiv 2021, arXiv:2103.01913."),
]

build("transformer-survey-visions-electronics", meta, s, refs, NOTE_EN, NOTE_AR)
print("W9C VIT DONE")
