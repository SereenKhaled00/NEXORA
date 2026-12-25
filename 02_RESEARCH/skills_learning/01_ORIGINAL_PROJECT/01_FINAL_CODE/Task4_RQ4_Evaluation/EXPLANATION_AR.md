# شرح Task 4 الرسمي — RQ4 Skill-Gap Evaluation

## شو الهدف؟

هذا التاسك **يفحص مكوّن Skill Gap** اللي جهزناه بـ Task 3، ولا يغيّر مهارات ESCO ولا ترتيب أي وظائف. إله ثلاث أجزاء منفصلة عشان النتائج تكون علميًا واضحة:

1. **Automated Technical QA:** نقارن حسابات Task 3 مع مرجع رياضي مستقل مبني على مجموعات ESCO URIs، ونقارن 13 حالة مع Expected Outputs ثابتة.
2. **Synthetic Error / Metric Demonstration:** نختبر طريقة حساب TP/FP/FN وPrecision/Recall/F1 باستخدام 8 حالات اختبار صناعية فيها أخطاء أضفناها عمدًا. نتائجها **مش دقة فعلية للنظام**.
3. **Real Data Missingness Diagnostics:** نقرأ 12 زوج Resume–Job من عينة Task 3 الحقيقية ونحلّل حالات `partial` و`unknown` **بدون ادعاء Ground Truth**.

## شرح المسميات

- **Matched Skills:** مهارات ESCO المطلوبة للوظيفة والتي توجد أيضًا في مهارات السيرة المرصودة.
- **Not-Evidenced Skills:** مهارات مطلوبة لكن ما عندنا دليل عليها ضمن البيانات المرصودة. **مش معناها المرشح ما يمتلكها.**
- **Unknown:** ما عندنا أدلة كافية عن مهارات السيرة أو الوظيفة، ولذلك ما بنعطي صفر بدل القيمة المجهولة.
- **Partial Evidence:** عندنا بعض المهارات، لكن غير مضمون وجود كل المهارات الفعلية؛ النتائج تبقى مبدئية.
- **TP:** نظامنا قال «مهارة مثبتة» والمرجع المستقل يقول «مثبتة».
- **FP:** النظام قال «مثبتة» لكن المرجع المستقل يقول «غير مثبتة».
- **FN:** النظام قال «غير مثبتة» لكن المرجع المستقل يقول «مثبتة».
- **TN:** الطرفان يقولان «غير مثبتة».

**المعادلات:** Precision = TP/(TP+FP)، Recall = TP/(TP+FN)، F1 = 2×Precision×Recall/(Precision+Recall). لما المقام صفر بنسجّل Not Defined بدل ما نخترع قيمة.

## نتائج التشغيل اللي تم اختبارها

| الفحص | النتيجة |
|---|---|
| مقارنة مرجع المجموعات | 13/13 PASS |
| Expected Outputs ثابتة | 13/13 PASS |
| Technical QA | 18/18 PASS |
| Unit Tests | 30/30 PASS |
| عينة Missing Data الحقيقية | 12 زوج (10 Partial + 2 Unknown) |
| Ground Truth مستقل | **غير موجود** |
| Precision/Recall/F1 الدلالية الفعلية | **غير مثبتة** |

## أهم الملفات

- `01_RQ4_Automated_Evaluation.ipynb`: Notebook تشغيل الفحوص، هو اللي افتحيه وشغليه Run All.
- `rq4_evaluation.py`: دوال التقييم، المرجع المستقل للمجموعات، وحساب مقاييس FP/FN.
- `run_rq4_evaluation.py`: سكربت تشغيل كامل ينتج ملفات التقييم.
- `test_rq4_evaluation.py`: 30 اختبار Unit Test على الحالات الطبيعية والحدّية.
- `rq4_validation_report.csv`: نتيجة 18 فحص QA.
- `rq4_technical_oracle_results.csv`: إثبات تطابق حسابات المجموعات على 13 حالة.
- `rq4_expected_output_comparison.csv`: تأكيد تطابق العينة المحفوظة مع النتائج المتوقعة.
- `rq4_synthetic_fault_injection.csv`: أمثلة FP/FN صناعية **لشرح المعادلات فقط**.
- `rq4_real_snapshot_missing_data_error_analysis.csv`: حالات نقص أدلة السيرة/الوظيفة وPartial Evidence.
- `rq4_ground_truth_annotation_template.csv`: قالب **فارغ** لمراجعة بشرية مستقلة *لو أصبحت متاحة مستقبلًا*، مش شغل منجز.
- `rq4_data_dictionary.csv`: قاموس تعريف أعمدة الملفات.
- `rq4_input_inventory.csv` و`rq4_output_inventory.csv`: بصمات الملفات لضمان ثبات النسخة.

## هل مطلوب Manual Review هسا؟

**لا** ضمن خطة التنفيذ الآلي الحالية. بس لازم في التقرير نقول بكل وضوح إننا تحققنا من **الصحة التقنية للحسابات والنتائج المتوقعة**، وما أثبتنا **الدقة الدلالية على بيانات حقيقية**. لا نستخدم رقم 0.75 في Demo كدليل على دقة نموذج Skill Gap.

## طريقة التشغيل عندك

1. فكّي الضغط وادمجي `FINAL_MEMBER_PACKAGE` مع فولدر المشروع اللي يحتوي Task 3.
2. افتحي Notebook `01_FINAL_CODE/Task4_RQ4_Evaluation/01_RQ4_Automated_Evaluation.ipynb`.
3. شغّلي **Restart Kernel and Run All Cells**.
4. تحققي من `13/13` و`18/18` و`30/30` ومن جملة `NOT ESTABLISHED` للـSemantic Accuracy.
5. بعد حفظ الـNotebook، شغّلي `02_FINAL_DATA/Task4_RQ4_Evaluation/Manifests/refresh_rq4_manifest.py` عشان تتحدث SHA-256.
