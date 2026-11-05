# Human review: 30 targeted cases



Labels and correctness are measured. Causes and translation fidelity require human verification.

The English reference supports comparison; it is not a literal-translation requirement. Valid paraphrases may differ.

For translation, check entities, negation, quantities, modality, tense and whether the NLI relation is preserved.

Suggested categories: negation, quantifier, lexical ambiguity, syntax, translation artifact, annotation ambiguity, other, uncertain.



## 1. test:4093 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200

Spanish premise: Este presupuesto hace algunas elecciones importantes, aunque dudosas, aunque solo sea implícitamente.

Spanish hypothesis: El presupuesto está haciendo algunos movimientos interesantes.

English reference premise: This budget makes some big--if dubious--choices, if only implicitly.

English reference hypothesis: The budget is making some interesting moves.

Machine premise: This budget makes some important, if doubtful, choices, if only implicitly.

Machine hypothesis: The budget is making some interesting moves.

Predictions: zero_shot: neutral; adapt_50: entailment; adapt_100: contradiction; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The gold entailment depends on interpreting important/dubious choices as interesting moves. Review this subjective paraphrase before attributing adaptation errors to syntax or negation.

Human finding: [pending]



## 2. test:4550 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200

Spanish premise: Si encuentra algún nombre Peculiar (Missouri) o que vengan como Surprise (Nebraska), simplemente Jot 'Em Down (Texas) Safely (Tennessee), a menos que, por supuesto, sean Errata (Mississippi).

Spanish hypothesis: Surprise es una ciudad de Nebraska.

English reference premise: If you find any Peculiar (Missouri) names or ones that comes as a Surprise (Nebraska), just Jot 'Em Down (Texas) Safely (Tennessee)--unless, of course, they are Errata (Mississippi).

English reference hypothesis: Surprise is a town in Nebraska.

Machine premise: If you find any names Peculiar (Missouri) or come as Surprise (Nebraska), just Jot 'Em Down (Texas) Safely (Tennessee), unless, of course, they're Errata (Mississippi).

Machine hypothesis: Surprise is a city in Nebraska.

Predictions: zero_shot: neutral; adapt_50: entailment; adapt_100: entailment; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): Place names are embedded as ordinary words in a wordplay sentence. The hypothesis extracts the Nebraska town. Check named-entity recognition and whether the correct 50-example result is lost at 200.

Human finding: [pending]



## 3. test:563 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200

Spanish premise: oh, eso de verdad no es realmente, oh consistente

Spanish hypothesis: Tienes razón acerca de que no sea consistente.

English reference premise: uh-huh that's true it is it's not really uh consistent

English reference hypothesis: You are correct about it not be consistent.

Machine premise: Oh, that's really not really, oh consistent

Machine hypothesis: You're right about not being consistent.

Predictions: zero_shot: neutral; adapt_50: entailment; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The disfluent premise says something is not consistent; the hypothesis agrees. Inspect double negatives and discourse agreement rather than assuming contradiction from negative words.

Human finding: [pending]



## 4. test:846 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200

Spanish premise: no lo sé, pero sigue pensando como en el campo cuando dijo eso pensé qué

Spanish hypothesis: Creo que fue en el país.

English reference premise: i don't know though but i still think like out in the country when she said that i was like what

English reference hypothesis: I believe it was out in the country.

Machine premise: I don't know, but he's still thinking like in the country when he said that I thought what

Machine hypothesis: I think it was in the country.

Predictions: zero_shot: neutral; adapt_50: entailment; adapt_100: entailment; adapt_200: contradiction; translate_test: entailment

Provisional agent observation (requires human verification): The premise is disfluent and country/campo can describe countryside or a nation. Review intended place meaning and shared referent; source clarity limits a confident causal explanation.

Human finding: [pending]



## 5. test:3122 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200

Spanish premise: Mzoudi afirma que se fue a casa a Marruecos para casarse, pero no pudo porque fue herido en un accidente automovilístico estando ya allí.

Spanish hypothesis: Mzoudi pudo haber estado involucrado en un accidente de coche en Marruecos.

English reference premise: Mzoudi claims he went home to Morocco to get married but could not because he was injured in a car accident there.

English reference hypothesis: Mzoudi may have been involved in a car accident in Morocco.

Machine premise: Mzoudi claims he went home to Morocco to get married, but couldn't because he was injured in a car accident while already there.

Machine hypothesis: Mzoudi may have been involved in a car accident in Morocco.

Predictions: zero_shot: contradiction; adapt_50: entailment; adapt_100: entailment; adapt_200: contradiction; translate_test: entailment

Provisional agent observation (requires human verification): The premise reports a claimed car accident in Morocco; the hypothesis uses 'may'. Only the 50/100 adaptations and translate-test match entailment. Review modality and the scope of 'could not', which concerns marriage rather than the accident.

Human finding: [pending]



## 6. test:4857 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200; translation_vs_english_reference_disagreement

Spanish premise: Además del léxico, la gramática, especialmente la sintaxis, también ha cambiado un poco, aunque de nuevo no tanto como para ser incomprensible para el lector moderno promedio.

Spanish hypothesis: La gramática ha cambiado, pero no mucho.

English reference premise: Besides the lexicon, grammar--especially syntax--has changed somewhat, too, though again not so much as to be incomprehensible to the average modern reader.

English reference hypothesis: Grammar has changed but not too much.

Machine premise: In addition to the lexicon, the grammar, especially the syntax, has also changed somewhat, though again not so much as to be incomprehensible to the average modern reader.

Machine hypothesis: The grammar has changed, but not much.

Predictions: zero_shot: contradiction; adapt_50: entailment; adapt_100: entailment; adapt_200: contradiction; translate_test: entailment

Provisional agent observation (requires human verification): The premise says grammar changed somewhat but remains understandable. The hypothesis is a shorter limited-change paraphrase. Check degree expressions and negation scope.

Human finding: [pending]



## 7. test:1649 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200; translation_vs_english_reference_disagreement; translation_fidelity_candidate

Spanish premise: El capitán Blood descubrió su cabeza y se inclinó silenciosamente en un saludo, que ella devolvió sosegada y formalmente.

Spanish hypothesis: Ella respondió al saludo del Capitán Blood de una manera formal y tranquila.

English reference premise: Captain Blood bared his head and bowed silently in a greeting which she returned composedly and formally.

English reference hypothesis: She responded to Captain Blood's greeting in a formal and calm way.

Machine premise: Captain Blood discovered her head and leaned silently into a greeting, which she returned quietly and formally.

Machine hypothesis: She responded to Captain Blood's greeting in a formal and calm manner.

Predictions: zero_shot: neutral; adapt_50: entailment; adapt_100: neutral; adapt_200: neutral; translate_test: entailment

Provisional agent observation (requires human verification): NLLB renders uncovering his head as discovering her head, changing the action and possessive. The greeting-return portion is preserved. Verify whether this corruption affects the hypothesis relation.

Human finding: [pending]



## 8. test:2812 — entailment

Selection: 50_correct_200_wrong; 50_improvement_lost_200; translation_vs_english_reference_disagreement

Spanish premise: Sería extremadamente difícil para un abogado de servicios legales en California saber si un cliente, que ha estado trabajando en la corriente migratoria en Arizona, ha cruzado temporalmente la frontera hacia México.

Spanish hypothesis: Un abogado de California no puede saber a ciencia cierta si su cliente ha cruzado temporalmente la frontera con México.

English reference premise: It would be extremely difficult for a legal services attorney in California to know whether a client, who has been working in the migrant stream in Arizona, has temporarily crossed the border into Mexico.

English reference hypothesis: A California attorney cannot know for sure if a client has temporarily crossed the border from Mexico.

Machine premise: It would be extremely difficult for a California legal services attorney to know if a client, who has been working in the Arizona immigration stream, has temporarily crossed the border into Mexico.

Machine hypothesis: A California attorney cannot know for sure whether his client has temporarily crossed the border with Mexico.

Predictions: zero_shot: contradiction; adapt_50: entailment; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The English reference hypothesis says from Mexico, while the premise says into Mexico; Spanish instead uses crossing the border with Mexico. Review source translation direction and the strength of extremely difficult versus cannot know for sure.

Human finding: [pending]



## 9. test:4541 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Se podría argumentar que la escritura debe ser fonémica, no fonética, pero los fonemas también cambian, aunque más despacio.

Spanish hypothesis: Hay un tercer tipo de palabra que no cambia, pero que rara vez se usa.

English reference premise: It might be argued that the writing should be phonemic, not phonetic, but phonemes change, too, though more slowly.

English reference hypothesis: There is a third type of word that does not change, but is rarely used.

Machine premise: One could argue that writing should be phonemic, not phonetic, but phonemes also change, albeit more slowly.

Machine hypothesis: There's a third kind of word that doesn't change, but it's rarely used.

Predictions: zero_shot: contradiction; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The hypothesis adds a third type of word and its usage frequency; those facts are not stated. All conditions predict contradiction. Review phoneme/word distinctions and whether a negative phrase is being overinterpreted; no causal mechanism is established.

Human finding: [pending]



## 10. test:2495 — neutral

Selection: 50_correct_200_wrong; neutral_predicted_contradiction_200

Spanish premise: Los museos están magníficamente diseñados y la mayoría proporciona folletos (generalmente en alemán, pero a menudo en inglés y francés) con información detallada sobre las exhibiciones; encontrará cajas diseminadas para pagos sin compromiso.

Spanish hypothesis: Los museos se encuentran a poca distancia.

English reference premise: Museums are superbly laid out, and most provide leaflets (usually in German, but often in English and French) with detailed information about the exhibits; you will find honesty boxes for payment freely dotted about.

English reference hypothesis: Museums are laid out within walking distance.

Machine premise: The museums are magnificently designed and most provide brochures (usually in German, but often in English and French) with detailed information on the exhibitions; you will find scattered boxes for uncommitted payments.

Machine hypothesis: The museums are within walking distance.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The premise describes museum layout and leaflets, not walking distance between museums. A hypothesis about geographic proximity is unsupported, not explicitly contradicted.

Human finding: [pending]



## 11. test:1459 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Antes de las enmiendas constitucionales posteriores a la guerra, había un número limitado de cláusulas que hacían a los estados responsables de los errores cometidos contra sus propios ciudadanos.

Spanish hypothesis: Solo hubo cuatro enmiendas a la constitución antes de la guerra.

English reference premise: Prior to the postbellum constitutional amendments, there were a limited number of clauses that made the states accountable for wrongs committed against their own citizens.

English reference hypothesis: There were only four amendments to the constitution before the war.

Machine premise: Before the post-war constitutional amendments, there were a limited number of clauses that held states accountable for mistakes committed against their own citizens.

Machine hypothesis: There were only four amendments to the constitution before the war.

Predictions: zero_shot: contradiction; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The hypothesis introduces exactly four amendments, whereas the premise discusses a limited number of clauses and state accountability. Review quantities and distinct objects of counting.

Human finding: [pending]



## 12. test:3144 — neutral

Selection: 50_correct_200_wrong; neutral_predicted_contradiction_200

Spanish premise: 23 de 2004 (casi dos tercios de los líderes conocidos de Al Qaeda habían sido asesinados o capturados).

Spanish hypothesis: Al Qaeda era una organización relativamente sin cambios que todavía podía funcionar con un liderazgo mínimo.

English reference premise: 23, 2004 (nearly two-thirds of the known leaders of al Qaeda had been killed or captured).

English reference hypothesis: Al Qaeda was a relatively flat organization that was still able to function with minimal leadership.

Machine premise: 23 of 2004 (nearly two-thirds of Al Qaeda's known leaders had been killed or captured).

Machine hypothesis: Al Qaeda was a relatively unchanged organization that could still function with minimal leadership.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The English reference describes a flat organization, but Spanish says relatively unchanged. That is a possible source-translation difference; neither claim about organizational structure follows directly from leaders being killed or captured.

Human finding: [pending]



## 13. test:301 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Um, por lo que nunca se dijo--

Spanish hypothesis: No me dijeron nada sobre el protocolo de seguridad.

English reference premise: Um, as far as never being told--

English reference hypothesis: I wasn't told anything about the safety protocol.

Machine premise: Um, so you never said--

Machine hypothesis: They didn't tell me anything about the security protocol.

Predictions: zero_shot: contradiction; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The premise is an incomplete conversational fragment and lacks the safety-protocol detail. NLLB also changes being told into you never said. Review source incompleteness separately from new translation changes.

Human finding: [pending]



## 14. test:351 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Y ella tenía tuberculosis y yo nunca me enteré de eso tampoco.

Spanish hypothesis: No sabía que casi murió de tuberculosis.

English reference premise: And she had tuberculosis and I never knew that either.

English reference hypothesis: I didn't know she almost died of TB.

Machine premise: And she had tuberculosis and I never heard of it either.

Machine hypothesis: I didn't know he almost died of tuberculosis.

Predictions: zero_shot: contradiction; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): NLLB selects he in the hypothesis where the reference uses she; Spanish does not specify the hypothesis subject explicitly. Nearly dying is also extra information beyond having tuberculosis.

Human finding: [pending]



## 15. test:4915 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Fui tan rápido como un rayo, ya sabes.

Spanish hypothesis: Fue el evento más rápido que hubiera experimentado nunca, ya sabes.

English reference premise: I was as fast as--as lightning, you know.

English reference hypothesis: It was the quickest event I had ever experiences, you know.

Machine premise: I was as fast as a lightning bolt, you know.

Machine hypothesis: It was the fastest event I'd ever experienced, you know.

Predictions: zero_shot: neutral; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): A speaker being fast does not establish that an event was the fastest in their experience. Review the shift in subject and the superlative; adaptation changes neutral to contradiction.

Human finding: [pending]



## 16. test:729 — neutral

Selection: neutral_predicted_contradiction_200

Spanish premise: Supuestamente en siete días van a revisar nuestros antecedentes y asegurarse de que no eres un ex convicto o que no tienes

Spanish hypothesis: La comprobación de antecedentes no se puede hacer tan rápido.

English reference premise: well supposedly in seven days they're going they're going to look through y our background and make sure you are not an ex-con or don't have

English reference hypothesis: The background check cannot get done that quickly.

Machine premise: Supposedly in seven days they're gonna go through our history and make sure you're not an ex-con or you don't have

Machine hypothesis: Background checks can't be done that fast.

Predictions: zero_shot: contradiction; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The premise reports a supposed seven-day check; the hypothesis asserts it cannot happen that quickly. Review modality and whether the premise guarantees feasibility. The gold neutral relation may rely on this distinction.

Human finding: [pending]



## 17. test:1738 — contradiction

Selection: contradiction_corrected_200; translation_vs_english_reference_disagreement

Spanish premise: Permíteme presentar al Capitán Blood. Bishop debe enfrentarlo de la mejor manera posible.

Spanish hypothesis: Perforce Bishop no tuvo una buena apariencia.

English reference premise: Let me present Captain Blood.   Perforce Bishop must put on the best face he could command.

English reference hypothesis: Perforce Bishop did not put on a strong appearance.

Machine premise: Let me introduce Captain Blood, Bishop must face him in the best possible way.

Machine hypothesis: Perforce Bishop didn't look good.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: contradiction; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The English premise uses 'Perforce' adverbially, while the hypothesis treats it as a name. Spanish also changes 'put on the best face' into facing someone as well as possible. Review source idiom/name ambiguity and whether the gold contradiction is defensible.

Human finding: [pending]



## 18. test:1341 — contradiction

Selection: contradiction_corrected_200

Spanish premise: 96 Y los padres y entrenadores que critican en lugar de alentar y no permiten que los jugadores se olviden de la derrota, provocan ansiedad intensa en algunos jóvenes.

Spanish hypothesis: Los entrenadores no dejan que los jugadores se olviden de la derrota.

English reference premise: 96 And parents and coaches who criticize rather than encourage and do not let players forget about defeat prompt intense anxiety in some youngsters.

English reference hypothesis: Coaches do not let players forget about defeat.

Machine premise: 96 And parents and coaches who criticize rather than encourage and do not allow players to forget about defeat cause intense anxiety in some youths.

Machine hypothesis: Coaches don't let players forget about defeat.

Predictions: zero_shot: entailment; adapt_50: entailment; adapt_100: entailment; adapt_200: contradiction; translate_test: entailment

Provisional agent observation (requires human verification): The gold label is contradiction, but the hypothesis resembles part of the premise. The premise may restrict its claim to a subset of coaches, while the hypothesis generalizes. That can weaken entailment without proving contradiction. Do not present the 200-example scored correction as verified semantic success without adjudication.

Human finding: [pending]



## 19. test:4653 — contradiction

Selection: contradiction_corrected_200

Spanish premise: Algunos nombres, aunque pueden ser objetables, no se modificaron.

Spanish hypothesis: Debido a las preocupaciones sobre la corrección política, todos los nombres potencialmente objetables fueron alterados.

English reference premise: Some names, although they may be objectionable, are not changed.

English reference hypothesis: Due to worries about political correctness, all potentially objectionable names were altered.

Machine premise: Some names, although objectionable, have not been modified.

Machine hypothesis: Due to concerns about political correctness, all potentially objectionable names were changed.

Predictions: zero_shot: neutral; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): Some objectionable names remain unchanged, conflicting with all objectionable names being changed. This is a candidate quantifier-and-negation correction, not proof of the internal mechanism.

Human finding: [pending]



## 20. test:1750 — contradiction

Selection: contradiction_corrected_200; translation_vs_english_reference_disagreement

Spanish premise: Su mano se cerró sobre la culata de una de las pistolas colgadas ante él.

Spanish hypothesis: Había perdido su arma y no la llevaba encima.

English reference premise: His hand closed over the butt of one of the pistols slung before him.

English reference hypothesis: He had lost his gun and did not have it on his person.

Machine premise: His hand closed on the back of one of the guns hanging in front of him.

Machine hypothesis: He'd lost his gun and he wasn't carrying it.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: contradiction; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): Grasping a pistol conflicts with not carrying a gun, subject to shared-person and possession interpretation. Check whether adaptation corrects the relevant contradiction rather than relying on vocabulary alone.

Human finding: [pending]



## 21. test:3442 — contradiction

Selection: contradiction_corrected_200

Spanish premise: La amenaza que venía no era de células durmientes.

Spanish hypothesis: Las células durmientes eran la única amenaza importante.

English reference premise: The threat that was coming was not from sleeper cells.

English reference hypothesis: Sleeper cells were the only threat of any significance.

Machine premise: The threat that came was not from sleeping cells.

Machine hypothesis: Sleeping cells were the only major threat.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: contradiction; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The premise excludes sleeper cells as the coming threat; the hypothesis makes them the only significant threat. The 100/200 models match contradiction. Review negation and exclusivity. NLLB's 'sleeping cells' is a terminology change requiring verification.

Human finding: [pending]



## 22. test:4853 — contradiction

Selection: contradiction_corrected_200; translation_fidelity_candidate

Spanish premise: Por lo tanto, las abolladuras se denominan nudgies, y las abolladuras mayores-- las que requieren más de $500 para repararse-- son owies.

Spanish hypothesis: Simplemente los llaman a todos abolladuras.

English reference premise: Thus, dents are called nudgies , and major dents--the ones that require more than $500 to repair-- are owies .

English reference hypothesis: They just call them all dents.

Machine premise: So the bulbs are called nudgies, and the larger bulbs -- those that require more than $500 to repair -- are owies.

Machine hypothesis: They just call 'em all bullshit.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): NLLB renders 'abolladuras' (dents) as 'bulbs' in the premise and an unrelated profanity in the hypothesis. This is a strong candidate for meaning corruption. Compare the original and translated NLI relations rather than assuming the corruption alone explains the prediction.

Human finding: [pending]



## 23. test:848 — contradiction

Selection: contradiction_corrected_200

Spanish premise: no lo sé, pero sigue pensando como en el campo cuando dijo eso pensé qué

Spanish hypothesis: Está justo en el medio de la ciudad.

English reference premise: i don't know though but i still think like out in the country when she said that i was like what

English reference hypothesis: It's right in the middle of the city.

Machine premise: I don't know, but he's still thinking like in the country when he said that I thought what

Machine hypothesis: It's right in the middle of the city.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): The premise is a disfluent fragment mentioning the country; the hypothesis locates something in the city without a clear shared referent. Review source ambiguity before treating the 200-example contradiction as a clear correction.

Human finding: [pending]



## 24. test:1240 — contradiction

Selection: contradiction_corrected_200

Spanish premise: La cocina china aterriza en Cuba, y se inventa la cocina cubano-china.

Spanish hypothesis: La comida china solo se encuentra en China

English reference premise: Chinese cooking lands in Cuba, and Cuban-Chinese cuisine is invented.

English reference hypothesis: Chinese food is only found in China.

Machine premise: Chinese cuisine landed in Cuba, and Cuban-Chinese cuisine was invented.

Machine hypothesis: Chinese food is only found in China.

Predictions: zero_shot: neutral; adapt_50: contradiction; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): Chinese cuisine in Cuba conflicts with 'only found in China'. All adaptations and translate-test correct the direct-transfer error. This is a candidate example of handling an exclusivity quantifier.

Human finding: [pending]



## 25. test:4623 — contradiction

Selection: contradiction_corrected_200; translation_fidelity_candidate

Spanish premise: Descubrirlo habría requerido una cooperación rápida y sustancial del gobierno alemán, que bien podría haber sido difícil de obtener.

Spanish hypothesis: En otras palabras, significa que acepto la ley en todo momento.

English reference premise: It is a way of saying,  I am an outlaw, a mountain man!

English reference hypothesis: In other words, it means that I abide by the law at all times.

Machine premise: To discover this would have required rapid and substantial cooperation from the German government, which might well have been difficult to obtain.

Machine hypothesis: In other words, it means I accept the law at all times.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): HIGH PRIORITY: the Spanish premise concerns German government cooperation; its English reference concerns declaring oneself an outlaw. These are not translations of one another. The machine translation follows the Spanish premise. Verify the original source row and Spanish gold relation; this may compromise the intended paired-language interpretation for this item.

Human finding: [pending]



## 26. test:930 — contradiction

Selection: contradiction_corrected_200; translation_fidelity_candidate

Spanish premise: no tienen nieve, no saben lo que es la nieve, se asustan cuando hay nieve en el patio, oh, Amarillo, bueno, está cerca de aquí, cuánto tiempo llevas en Raleigh

Spanish hypothesis: La gente de Amarillo está muy acostumbrada a la nieve.

English reference premise: they don't have snow they don't know what snow is they freak out when there's snow on the ground  oh Amarillo well that's close to here how long have you been in Raleigh

English reference hypothesis: People in Amarillo are really used to snow.

Machine premise: They don't have snow, they don't know what snow is, they get scared when there's snow in the yard, oh, Yellow, well, it's near here, how long have you been in Raleigh?

Machine hypothesis: The people of Yellow are very used to snow.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: neutral

Provisional agent observation (requires human verification): NLLB translates the place name Amarillo as Yellow in both sentences. The absence-versus-familiarity conflict remains potentially recoverable. Review whether the source's pronouns refer to Amarillo and whether the named-entity change affects the NLI relation.

Human finding: [pending]



## 27. test:903 — contradiction

Selection: contradiction_corrected_200; translation_vs_english_reference_disagreement; translation_fidelity_candidate

Spanish premise: Creo que solo necesitas uno

Spanish hypothesis: Sé que lo necesitarás en vano.

English reference premise: i think just one is all you need

English reference hypothesis: I know you'll need twently.

Machine premise: I think you just need one.

Machine hypothesis: I know you'll need it for nothing.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: contradiction; adapt_200: contradiction; translate_test: contradiction

Provisional agent observation (requires human verification): The English reference hypothesis says 'twently' (apparently a numerical typo), while Spanish says 'en vano' (in vain). NLLB's 'for nothing' follows Spanish more closely than the English reference. Review source translation/gold validity separately from NLLB fidelity.

Human finding: [pending]



## 28. test:2106 — neutral

Selection: 50_correct_200_wrong; translation_fidelity_candidate

Spanish premise: Después viene Bona, un centro de cestería que también se anuncia como el hogar de la danza kecak.

Spanish hypothesis: Bona presenta el baile kecak de forma prominente.

English reference premise: Then comes Bona, a center of basketry which also bills itself as the home of the kecak dance.

English reference hypothesis: Bona features the kecak dance prominently.

Machine premise: Then comes Bona, a midwifery center that also advertises itself as the home of the kecak dance.

Machine hypothesis: Bona presents the kecak dance prominently.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: entailment; translate_test: neutral

Provisional agent observation (requires human verification): Machine translation renders 'cestería' (basketry) as 'midwifery'. The NLI decision remains neutral for translate-test, showing that a translation error need not cause a scored error. Also review whether the gold neutral label is debatable given 'home of the dance'.

Human finding: [pending]



## 29. test:3720 — entailment

Selection: translation_vs_english_reference_disagreement; translation_fidelity_candidate

Spanish premise: 00 menos de 6 años - Tour gratuito y tarifa militar de 3 $.

Spanish hypothesis: La tarifa militar es de 3 $ y gratuita para menores de seis años.

English reference premise: 00 Under 6 yr - Free Tour and Military Rate $3.

English reference hypothesis: The Military Rate is $3 and free for those under the age of six.

Machine premise: $500 less than 6 years - Free tour and $3 military fee.

Machine hypothesis: The military fee is $3 and free for children under six.

Predictions: zero_shot: neutral; adapt_50: neutral; adapt_100: neutral; adapt_200: contradiction; translate_test: entailment

Provisional agent observation (requires human verification): NLLB introduces '$500' from a malformed opening '00'. The original price statement is noisy, but the $3 military rate and under-six condition are retained. A scored-correct translation may still contain invented information.

Human finding: [pending]



## 30. test:1821 — neutral

Selection: translation_vs_english_reference_disagreement; translation_fidelity_candidate

Spanish premise: Y al instante habría recordado las palabras si hubiera podido.

Spanish hypothesis: Ella también habría recordado la música si hubiera podido.

English reference premise: And instantly would have recalled the words had she been able.

English reference hypothesis: She also would have remembered the music if she had been able.

Machine premise: And I would have remembered the words instantly if I could.

Machine hypothesis: She, too, would have remembered the music if she could.

Predictions: zero_shot: entailment; adapt_50: entailment; adapt_100: entailment; adapt_200: entailment; translate_test: neutral

Provisional agent observation (requires human verification): NLLB changes an implicit female third-person subject to first person. Remembering words does not establish remembering music. Review whether person changes alter the referent relationship.

Human finding: [pending]
