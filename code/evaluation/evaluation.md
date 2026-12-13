# Evaluation — scored run

Generated 2026-12-12 21:48 by `code/evaluation/main.py` over `output.csv` and the agent traces in `traces/`.

## Summary

- Cases: 500 | PASS 459 | PASS_WITH_ISSUES 41 | FAIL 0
- Header matches contract: True | rows in CSV: 500 | unexpected case IDs: none
- Engine-only fallback rows: 0

### Most common issues

- 14 × reasoning: question asks for a timestamp but no creative recommendation cites one
- 10 × reasoning: test is priced in the request but cost/fit fields are missing
- 4 × reasoning: decision rule does not mention the secondary limit
- 3 × reasoning: question asks for a test but none proposed
- 2 × reasoning: ab-test_N finding does not quote arm_N result (8.05)
- 2 × reasoning: ab-test_N finding does not quote arm_N result (4.03)
- 1 × reasoning: ab-test_N finding does not quote arm_N result (9.51)
- 1 × reasoning: ab-test_N finding does not quote arm_N result (7.04)
- 1 × reasoning: proposed test lacks varied/held_fixed
- 1 × reasoning: ab-test_N finding does not quote arm_N result (2356.6)
- 1 × reasoning: ab-test_N finding does not quote arm_N result (4246.6)
- 1 × reasoning: ab-test_N finding does not quote arm_N result (5.47)
- 1 × reasoning: rationale states $120 unallocated but the plan leaves $60
- 1 × reasoning: ab-test_N finding does not quote arm_N result (5.8)
- 1 × reasoning: ab-test_N finding does not quote arm_N result (3.55)

## Method

Each case is re-derived from the raw tables, independent of the agent's own numbers: evidence (trace steps, citations, cutoff), reasoning (recomputed metrics, comparison findings, test design, cost and timing), and decision (eligibility, caps, ad limits, budget, secondary limit, reconciliation). Verdicts: PASS = no issues; PASS_WITH_ISSUES = decision valid but evidence or reasoning gaps; FAIL = a hard constraint is broken or the row is missing.

## Verdicts

| case_id | verdict | reason | relevant steps |
|---|---|---|---|
| case_36 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_37 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_38 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_41 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_43 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_44 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_46 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_47 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_48 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_49 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_50 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_52 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_54 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_55 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_57 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_58 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_59 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_60 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_61 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_62 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_63 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_64 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_65 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_67 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_68 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_70 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_71 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_72 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_73 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_74 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_75 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_76 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_77 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_78 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_80 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_81 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_82 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_83 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_85 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_86 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_87 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_88 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_89 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_90 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_91 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_93 | PASS_WITH_ISSUES | R: ab-test_93 finding does not quote arm_01 result (9.51); R: ab-test_93 finding does not quote arm_02 result (7.04); R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_94 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_99 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_100 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_101 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_102 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_103 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_106 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_107 | PASS_WITH_ISSUES | R: question asks for a test but none proposed | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_109 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_111 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_112 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_113 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_114 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_115 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_116 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_117 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_118 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_119 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_121 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_122 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_123 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_124 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_126 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_127 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_128 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_129 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_131 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_132 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_133 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_134 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_135 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_138 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_139 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_140 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_141 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_142 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_143 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_145 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_147 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_148 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_149 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_150 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_151 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_152 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_153 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_155 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_156 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_157 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_158 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_160 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_161 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_162 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_164 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_165 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_166 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_168 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_169 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_170 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_171 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_172 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_173 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_175 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_176 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_177 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_178 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_179 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_180 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_182 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_183 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_184 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_188 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_189 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_190 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_191 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_192 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_193 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_195 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_196 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_197 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_198 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_199 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_200 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_201 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_202 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_205 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_207 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_208 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_209 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_210 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_211 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_212 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_213 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_214 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_215 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_216 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_217 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_218 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_219 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_221 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_222 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_224 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_225 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_226 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_227 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_228 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_229 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_231 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_232 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_233 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_234 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_235 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_236 | PASS_WITH_ISSUES | R: decision rule does not mention the secondary limit | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_237 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_238 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_240 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_241 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_242 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_243 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_244 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_245 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_246 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_247 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_249 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_250 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_251 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_253 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_254 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_255 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_256 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_257 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_258 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_260 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_261 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_263 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_264 | PASS_WITH_ISSUES | R: proposed test lacks varied/held_fixed | engine:default_plan, llm:plan, engine:final_plan |
| case_265 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_266 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_267 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_268 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_270 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_272 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_273 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_274 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_275 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_276 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_277 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_281 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_282 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_283 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_285 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_287 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_288 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_289 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_290 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_291 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_293 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_294 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_295 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_296 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_297 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_298 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_299 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_300 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_302 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_303 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_304 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_305 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_306 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_307 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_308 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_309 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_311 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_312 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_313 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_314 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_315 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_316 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_317 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_318 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_319 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_320 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_322 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_323 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_325 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_326 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_327 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_328 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_329 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_330 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_331 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_332 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_333 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_334 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_335 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_336 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_337 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_339 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_340 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_342 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_343 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_346 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_347 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_348 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_349 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_350 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_351 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_352 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_353 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_354 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_355 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_358 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_359 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_360 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_361 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_362 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_364 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_365 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_366 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_367 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_370 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_371 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_372 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_374 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_375 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_376 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_377 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_378 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_379 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_380 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_382 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_383 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_384 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_385 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_386 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_387 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_388 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_389 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_390 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_391 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_392 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_393 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_394 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_395 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_396 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_397 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, engine:final_plan |
| case_398 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_399 | PASS_WITH_ISSUES | R: ab-test_399 finding does not quote arm_01 result (2356.6); R: ab-test_399 finding does not quote arm_02 result (4246.6) | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_400 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_401 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_402 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_404 | PASS_WITH_ISSUES | R: decision rule does not mention the secondary limit | engine:default_plan, llm:plan, engine:final_plan |
| case_406 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_407 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_408 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_409 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_411 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_412 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_413 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_414 | PASS_WITH_ISSUES | R: test is priced in the request but cost/fit fields are missing | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_415 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_416 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_417 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_418 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_419 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_421 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_422 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_423 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_424 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_425 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_426 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_427 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_429 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_430 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_431 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_432 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_433 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_434 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_435 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_436 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_437 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_438 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_440 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_441 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_442 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_443 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_444 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_446 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_447 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_448 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_449 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:test_followup |
| case_450 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_451 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_452 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_453 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_454 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_455 | PASS_WITH_ISSUES | R: ab-test_455 finding does not quote arm_01 result (5.47); R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_456 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_457 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_458 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_459 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_460 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_461 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_462 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_463 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_464 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_465 | PASS_WITH_ISSUES | R: decision rule does not mention the secondary limit | engine:default_plan, llm:plan, engine:final_plan |
| case_466 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_467 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_468 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_469 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_470 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_471 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_472 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_473 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_474 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_477 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_479 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_480 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_481 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_482 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_483 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_484 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_485 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_486 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_487 | PASS_WITH_ISSUES | R: rationale states $120 unallocated but the plan leaves $60 | engine:default_plan, llm:plan, engine:final_plan |
| case_488 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_490 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_491 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_492 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_494 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_495 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_497 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_498 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_499 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_500 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_501 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_502 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_503 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_505 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_507 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_510 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_512 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_513 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_514 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_515 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_516 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_517 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_518 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_519 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_520 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_521 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_522 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_523 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_525 | PASS_WITH_ISSUES | R: decision rule does not mention the secondary limit | engine:default_plan, llm:plan, engine:final_plan |
| case_526 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_528 | PASS_WITH_ISSUES | R: ab-test_528 finding does not quote arm_01 result (5.8) | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_529 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_531 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_532 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_533 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_534 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_535 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_536 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_537 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_538 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_539 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_541 | PASS_WITH_ISSUES | R: ab-test_541 finding does not quote arm_02 result (3.55) | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_542 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_543 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_544 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_545 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_546 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_547 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_548 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_550 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_551 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_552 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_553 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_554 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_555 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_556 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_557 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_559 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_561 | PASS_WITH_ISSUES | R: ab-test_561 finding does not quote arm_02 result (3.98) | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_562 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_565 | PASS_WITH_ISSUES | R: ab-test_565 finding does not quote arm_02 result (5.6) | engine:default_plan, llm:plan, engine:final_plan |
| case_567 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_568 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_569 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan, llm:rewrite |
| case_570 | PASS_WITH_ISSUES | R: question asks for a test but none proposed | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_571 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_572 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_573 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_574 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_575 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_576 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_577 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_578 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_579 | PASS_WITH_ISSUES | R: question asks for a timestamp but no creative recommendation cites one | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan |
| case_580 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_581 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_582 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_584 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_585 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_586 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_587 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_588 | PASS_WITH_ISSUES | R: ab-test_588 finding does not quote arm_01 result (7.51); R: ab-test_588 finding does not quote arm_02 result (5.57) | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_589 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_590 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_591 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_592 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_593 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_595 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_596 | PASS_WITH_ISSUES | R: question asks for a test but none proposed | engine:default_plan, llm:plan, engine:final_plan, llm:test_followup |
| case_597 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_598 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_599 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_600 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_601 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_602 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_603 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_604 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_605 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_606 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_607 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_608 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_609 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_610 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_611 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_612 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_613 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_614 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_617 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_618 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_619 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_620 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_621 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_622 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_624 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_625 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_626 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_627 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_628 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_629 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_631 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_632 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_634 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_635 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_638 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_639 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_640 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, engine:final_plan |
| case_641 | PASS | Evidence, metrics, comparisons and constraints all check out. | engine:default_plan, llm:plan, llm:exclusion_review, engine:final_plan, llm:rewrite |
| case_642 | PASS_WITH_ISSUES | R: ab-test_642 finding does not quote arm_01 result (8.05); R: ab-test_642 finding does not quote arm_02 result (4.03) | engine:default_plan, llm:plan, engine:final_plan |
| case_643 | PASS_WITH_ISSUES | R: ab-test_643 finding does not quote arm_01 result (8.05); R: ab-test_643 finding does not quote arm_02 result (4.03) | engine:default_plan, llm:plan, engine:final_plan |
