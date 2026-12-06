"""The words of the ``refute demo`` pages, in English and Brazilian Portuguese (the v0.5.21 charter,
sections 2 and 4; OPEN-V0521, #218 comment 7456706960, items 2 and 4).

Only words live here: every number, status, class and reason on a page is read from ``run.json``.
The test names, the coverage units, the classes' reasons and the plan stay as the code writes them
(in English), so that they can be compared with ``run.json``; the pages say so.

Vocabulary: the verdict words stay Refute's own (``SURVIVED``, ``REFUTED``, ``WEAKENED``,
``INCONCLUSIVE``; tests ``PASS``, ``FAIL``, ``INCONCLUSIVE``), with a gloss. The forbidden words of
``refute.demo`` (English) and ``FORBIDDEN_WORDS_PT_BR`` (Brazilian Portuguese) never appear.
"""

from __future__ import annotations

LANGS = ("en", "pt-BR")

# The scenes, in the order of OPEN-V0521, item 2.
SCENE_KEYS = ("star", "dims", "guess", "tests", "curtain", "seal")

T: dict[str, dict[str, object]] = {
    "en": {
        "html_lang": "en",
        "report_title": "Refute demo: five synthetic scenarios",
        "animation_title": "Refute in action: the demo, scene by scene",
        "labels": (
            "Synthetic demonstration · exploratory · method_status: not_validated · not a verdict "
            "on any real star · plan executed: fast_plan_dict() (the test suite's fast plan, not a "
            "v0.5-line battery)"
        ),
        # the same labels as one short line, on every scene and section (STOPA-V0521, item 1 a)
        "labels_short": (
            "synthetic · exploratory · method_status: not_validated · not a verdict on any real "
            "star · plan: fast_plan_dict(), not a v0.5-line battery"
        ),
        "tech_title": "Technical details",
        "motto": (
            "Agents propose. Deterministic tests decide. In this demo the proposer is the search "
            "code; no AI agent runs."
        ),
        "intro": (
            "Each light curve below is made by Refute's own generator: four carry a known injected "
            "signal, and one (noise) carries none. Each is checked by the same code that checks "
            "real data. It is not a verdict on any real star, and it validates nothing:"
        ),
        "lead": "Exploratory: a synthetic demonstration.",
        "from_run": (
            "Every number, status and class on this page is read from run.json, which this run "
            "wrote once in the same folder. Test names, coverage units and reasons are shown as "
            "the code writes them."
        ),
        "seed": "Seed: {seed}.",
        "plan": (
            "Plan executed: fast_plan_dict() = {plan}, the test suite's fast plan (not a v0.5-line "
            "battery)."
        ),
        "expect_none": (
            "Seed {seed}: the expectations are written for the fixed seed {fixed} only, so they "
            "were not checked."
        ),
        "expect_bad": "Expectations (expected.json): DEMO MISMATCH: {items}",
        "expect_ok": "Expectations (expected.json, seed {fixed}): every class as expected.",
        "expect_ok_short": "Expectations (expected.json): every class as expected.",
        "expect_none_short": (
            "Expectations (expected.json): not checked, because this run's seed is not the fixed "
            "one (see Technical details)."
        ),
        "cov_word": "coverage",
        "tech_reasons": "Each scenario's class and its reason, as the code writes it:",
        "reason_line": "{scenario}: {klass}; reason: {reason}.",
        "broke_some": "Tests that broke: {names}.",
        "broke_none": "No test broke.",
        "summary_head": ("scenario", "class", "expected"),
        "not_checked": "not checked",
        "injected": "Injected",
        "found": "The search found",
        "tested": "The tests attacked (the candidate after its refit)",
        "klass": "Class",
        "expected_word": "expected",
        "table_head": ("test", "status", "severity", "coverage"),
        "no_candidate": "no candidate",
        "found_text": (
            "a periodic dip: period {period} d, depth {depth} ppm, duration {duration} h, SNR "
            "{snr}, {n} transits"
        ),
        "none_declared": "none declared",
        "zero_cov": "INCONCLUSIVE (zero coverage; recorded {status})",
        "no_cov": "INCONCLUSIVE (no coverage declared; recorded {status})",
        "rounds": "Hidden years of holdout_by_year: {rounds}.",
        "figure_caption": (
            "Drawn from run.json: top, the detrended synthetic curve binned to one hour, sectors "
            "side by side (gaps removed), with red lines at the dips the search found; bottom, the "
            "candidate's even and odd dips folded and binned, with its box depth."
        ),
        "fig_curve_y": "detrended flux",
        "fig_curve_x": "days (sectors side by side)",
        "fig_fold_x": "hours from the predicted centre",
        "fig_even": "even dips",
        "fig_odd": "odd dips",
        "fig_box": "box depth",
        "fig_none": "no candidate: nothing to fold",
        "fig_no_curve": "no curve recorded",
        "limits_title": "Limits",
        "limits": (
            "Synthetic demonstration; exploratory; method_status: not_validated. Not a verdict on "
            "any real star. The pages only show: the classes come from the test code. Anyone can "
            "make these pages again with one command: refute demo --out <a new folder>."
        ),
        # animation
        "controls": {
            "scenario": "Scenario",
            "pause": "Pause",
            "resume": "Continue",
            "next": "Next scene",
            "restart": "Restart",
            "progress": "Scene {i} of 6",
        },
        "scene_title": {
            "star": "1. The star",
            "dims": "2. The light that dims",
            "guess": "3. The guess, written before the tests (no lock in this demo)",
            "tests": "4. The tests attack, one by one",
            "curtain": "5. The curtain of hidden data",
            "seal": "6. The seal",
        },
        "what_happens": "What this run did:",
        "star_story": "A star's light, measured again and again. The line shows how bright it is.",
        "star_real": (
            "The computer made this curve: Refute's own generator, with {injected}. {n} "
            "measurements in {k} sectors, observing years {years}, shown here after the slow trend "
            "is removed and binned to one hour."
        ),
        "dims_story_found": "Now and then the light dims a little. Is something passing in front?",
        "dims_story_none": "The search looked for a dip that comes back again and again.",
        "dims_real_found": (
            "The search code (a box search, astropy's BoxLeastSquares) found {found}. The red "
            "lines mark where those dips fall."
        ),
        "dims_real_none": "The search code found no candidate: there is no dip to attack.",
        "guess_story": (
            "The proposer writes its guess on a card. In a real claim, Refute locks the card (a "
            "SHA-256 hash) before any hidden data are read, so no one can change it later."
        ),
        "guess_real_found": (
            "This demo run makes no lock and computes no hash: the card is the candidate held in "
            "memory, refitted, and it goes straight to the tests. The card: {tested}."
        ),
        "guess_real_none": (
            "This demo run makes no lock and computes no hash, and here there is no candidate, so "
            "the card stays empty and the tests have nothing to attack."
        ),
        "robot_label": "AI proposes",
        "robot_sub": "here: the search code",
        "vault_label": "this run locks nothing",
        "vault_sub": "the vault stays open and empty",
        "card_title": "The guess",
        "card_empty": "no candidate",
        "tests_story": "Each test tries to break the guess. Each one asks a question.",
        "tests_real": (
            "The tests of the plan, in the order the code lists them, with the status and the "
            "coverage this run recorded. A test that examined no data is shown INCONCLUSIVE; a "
            "test the code did not run is marked so."
        ),
        "undecided_zero": "could not decide: its recorded coverage is zero",
        "undecided_none": "could not decide: it declared no coverage",
        "not_run": "not run: there was no candidate to attack",
        "fold_caption": (
            "Even dips (blue) and odd dips (coral), folded on the candidate and binned, from "
            "run.json."
        ),
        "fold_PASS": (
            "odd_even PASS: the odd and even depths agree within the test's limit (no difference "
            "beyond it was measured)."
        ),
        "fold_FAIL": (
            "odd_even FAIL: the odd and even depths differ by more than the test's limit. One "
            "possible cause is two stars eclipsing each other in turn; the drawing is that "
            "possibility, not something the test establishes."
        ),
        "fold_other": "odd_even {status}: the test could not decide whether the depths differ.",
        "curtain_story": (
            "Part of the data hides behind a curtain. Looking only at the other years, the test "
            "tries to find the dips again by itself; if it can, it predicts where they should "
            "fall in the hidden year. The curtain opens only if the checks made before reading "
            "pass; then the predicted places, the bands around them and some control places are "
            "measured."
        ),
        "curtain_real": (
            "In this run the holdout_by_year test hid one observing year at a time. In each round "
            "it ran its own search on the other years (it does not use the card of scene 3) and, "
            "if that search allowed it, predicted where the dips should fall in the hidden year. "
            "Before reading, the round checks the prediction (for example, that the timing is "
            "precise enough); only a round whose checks passed read the hidden year: it removed "
            "the slow trend of that year once, then measured the predicted dip windows, the "
            "bands around them and control windows. A round may stop at any earlier step, "
            "without reading it. A curtain "
            "opens only over a year that was read. The hidden years are part of the same "
            "synthetic curve, and nothing was locked first. holdout_by_year: {status} "
            "({coverage})."
        ),
        "curtain_pass": (
            "PASS: in at least one hidden year a strong enough dip appeared where the other years "
            "predicted, and no hidden year failed (other years may have given no answer)."
        ),
        "curtain_fail": (
            "FAIL: in at least one hidden year that was read, no strong enough dip appeared where "
            "the other years predicted."
        ),
        "curtain_undecided": "No hidden year gave an answer: the curtain decided nothing.",
        "hidden_year": "hidden year {year}: {status}",
        "round_read": (
            "hidden year {year}: {status}, read; {with_data} of {predicted} predicted dip windows "
            "had data"
        ),
        "round_unread": "hidden year {year}: {status}, stopped before reading the hidden year",
        "seal_story": {
            "SURVIVED": (
                "Nothing broke the guess. It SURVIVED, for now; tomorrow someone may try again."
            ),
            "REFUTED": "An attack broke the guess. It was REFUTED.",
            "WEAKENED": "The guess held, with a warning: WEAKENED.",
            "INCONCLUSIVE": "The tests could not decide: INCONCLUSIVE, no verdict either way.",
        },
        "seal_real": (
            "The class comes from the test code, not from this animation; the code's own reason "
            "is in Technical details."
        ),
        "seal_code": "",
        "light": {
            "held": "held",
            "broke": "broke",
            "undecided": "could not decide",
            "not_run": "not run",
        },
        "seal_expected": "expected.json says {expected}: {verdict}.",
        "seal_match": "as expected",
        "seal_mismatch": "DEMO MISMATCH",
        "seal_unchecked": "not checked at this seed",
        "side_title": "The five scenarios side by side",
        "side_head": ("scenario", "class", "expected", "check"),
        "events": "What happened in this run",
        "ev_data": "data: {n} measurements, {k} sectors, years {years}",
        "ev_search": "search: {found}",
        "ev_guess": "candidate for the tests: {tested} (no lock)",
        "ev_test": "test {name}: {status} ({coverage})",
        "ev_curtain": "holdout_by_year: {status}; {rounds}",
        "ev_seal": "class: {klass}{expected}",
        "no_rounds": "no hidden-year round recorded",
        "noscript": "Without a script, the six scenes are shown one below the other.",
    },
    "pt-BR": {
        "html_lang": "pt-BR",
        "report_title": "Demo do Refute: cinco cenários sintéticos",
        "animation_title": "O Refute em ação: o demo, cena por cena",
        "labels": (
            "Demonstração sintética · exploratório (exploratory) · method_status: not_validated · "
            "não é um veredito sobre nenhuma estrela real · plano executado: fast_plan_dict() (o "
            "plano rápido da suíte de testes, não uma bateria da linha v0.5)"
        ),
        "labels_short": (
            "sintético · exploratório (exploratory) · method_status: not_validated · não é um "
            "veredito sobre nenhuma estrela real · plano: fast_plan_dict(), não uma bateria da "
            "linha v0.5"
        ),
        "tech_title": "Detalhes técnicos",
        "motto": (
            "Os robôs (a IA) propõem. Os testes decidem. Neste demo quem propõe é o código da "
            "busca; nenhum agente de IA roda."
        ),
        "intro": (
            "Cada curva de luz abaixo foi feita pelo gerador do próprio Refute: quatro levam um "
            "sinal injetado conhecido, e uma (noise, ruído) não leva nenhum. Cada uma é checada "
            "pelo mesmo código que checa dados reais. Não é um veredito sobre nenhuma estrela real "
            "e não valida nada:"
        ),
        "lead": "Exploratório: uma demonstração sintética.",
        "from_run": (
            "Todo número, estado e classe desta página é lido do run.json, que esta execução "
            "gravou uma vez na mesma pasta. Nomes dos testes, unidades de cobertura e motivos "
            "aparecem como o código os escreve, em inglês."
        ),
        "seed": "Semente: {seed}.",
        "plan": (
            "Plano executado: fast_plan_dict() = {plan}, o plano rápido da suíte de testes (não "
            "uma bateria da linha v0.5)."
        ),
        "expect_none": (
            "Semente {seed}: as expectativas foram escritas só para a semente fixa {fixed}, então "
            "não foram checadas."
        ),
        "expect_bad": "Expectativas (expected.json): DEMO MISMATCH: {items}",
        "expect_ok": (
            "Expectativas (expected.json, semente {fixed}): todas as classes como esperado."
        ),
        "expect_ok_short": "Expectativas (expected.json): todas as classes como esperado.",
        "expect_none_short": (
            "Expectativas (expected.json): não checadas, porque a semente desta execução não é a "
            "fixa (veja Detalhes técnicos)."
        ),
        "cov_word": "cobertura",
        "tech_reasons": (
            "A classe de cada cenário e o seu motivo, como o código o escreve (em inglês):"
        ),
        "reason_line": "{scenario}: {klass}; motivo: {reason}.",
        "broke_some": "Testes que quebraram: {names}.",
        "broke_none": "Nenhum teste quebrou.",
        "summary_head": ("cenário", "classe", "esperada"),
        "not_checked": "não checada",
        "injected": "Injetado",
        "found": "A busca achou",
        "tested": "Os testes atacaram (o candidato depois do reajuste)",
        "klass": "Classe",
        "expected_word": "esperada",
        "table_head": ("teste", "estado", "gravidade", "cobertura"),
        "no_candidate": "nenhum candidato",
        "found_text": (
            "uma queda periódica: período {period} d, profundidade {depth} ppm, duração "
            "{duration} h, SNR {snr}, {n} trânsitos"
        ),
        "none_declared": "nenhuma declarada",
        "zero_cov": "INCONCLUSIVE (cobertura zero; registrado {status})",
        "no_cov": "INCONCLUSIVE (nenhuma cobertura declarada; registrado {status})",
        "rounds": "Anos escondidos do holdout_by_year: {rounds}.",
        "figure_caption": (
            "Desenhado a partir do run.json: em cima, a curva sintética sem a tendência lenta, em "
            "médias de uma hora, setores lado a lado (sem os intervalos), com linhas vermelhas nas "
            "quedas que a busca achou; embaixo, as quedas pares e ímpares do candidato, dobradas e "
            "em médias, com a profundidade da caixa."
        ),
        "fig_curve_y": "fluxo sem tendência",
        "fig_curve_x": "dias (setores lado a lado)",
        "fig_fold_x": "horas a partir do centro previsto",
        "fig_even": "quedas pares",
        "fig_odd": "quedas ímpares",
        "fig_box": "profundidade da caixa",
        "fig_none": "nenhum candidato: nada para dobrar",
        "fig_no_curve": "nenhuma curva registrada",
        "limits_title": "Limites",
        "limits": (
            "Demonstração sintética; exploratório; method_status: not_validated. Não é um veredito "
            "sobre nenhuma estrela real. As páginas só mostram: as classes vêm do código dos "
            "testes. Qualquer pessoa gera estas páginas de novo com um comando: refute demo --out "
            "<uma pasta nova>."
        ),
        "controls": {
            "scenario": "Cenário",
            "pause": "Pausar",
            "resume": "Continuar",
            "next": "Próxima cena",
            "restart": "Recomeçar",
            "progress": "Cena {i} de 6",
        },
        "scene_title": {
            "star": "1. A estrela",
            "dims": "2. A luz que diminui",
            "guess": "3. O palpite, escrito antes dos testes (sem tranca neste demo)",
            "tests": "4. Os testes atacam, um por um",
            "curtain": "5. A cortina dos dados escondidos",
            "seal": "6. O selo",
        },
        "what_happens": "O que esta execução fez:",
        "star_story": (
            "A luz de uma estrela, medida o tempo todo. A linha mostra quanto ela brilha."
        ),
        "star_real": (
            "O computador fez esta curva: o gerador do próprio Refute, com {injected}. {n} medidas "
            "em {k} setores, anos de observação {years}, mostradas aqui sem a tendência lenta e em "
            "médias de uma hora."
        ),
        "dims_story_found": (
            "De vez em quando a luz diminui um pouquinho. Será que tem algo passando na frente?"
        ),
        "dims_story_none": "A busca procurou uma queda que volta de tempos em tempos.",
        "dims_real_found": (
            "O código da busca (uma busca de caixa, o BoxLeastSquares do astropy) achou {found}. "
            "As linhas vermelhas marcam onde essas quedas caem."
        ),
        "dims_real_none": "O código da busca não achou nenhum candidato: não há queda para atacar.",
        "guess_story": (
            "Quem propõe escreve o palpite num cartão. Num pedido real, o Refute tranca o cartão "
            "(um hash SHA-256) antes de ler qualquer dado escondido, e ninguém pode trocar depois."
        ),
        "guess_real_found": (
            "Esta execução do demo não faz tranca nem calcula hash: o cartão é o candidato "
            "guardado na memória, reajustado, e vai direto para os testes. O cartão: {tested}."
        ),
        "guess_real_none": (
            "Esta execução do demo não faz tranca nem calcula hash e, aqui, não há candidato: o "
            "cartão fica vazio e os testes não têm o que atacar."
        ),
        "robot_label": "IA propõe",
        "robot_sub": "aqui: o código da busca",
        "vault_label": "esta execução não tranca nada",
        "vault_sub": "o cofre fica aberto e vazio",
        "card_title": "O palpite",
        "card_empty": "nenhum candidato",
        "tests_story": "Cada teste tenta derrubar o palpite. Cada um faz uma pergunta.",
        "tests_real": (
            "Os testes do plano, na ordem em que o código os lista, com o estado e a cobertura que "
            "esta execução registrou. Um teste que não examinou dados aparece INCONCLUSIVE; um "
            "teste que o código não rodou aparece marcado assim."
        ),
        "undecided_zero": "não deu para decidir: a cobertura registrada é zero",
        "undecided_none": "não deu para decidir: o teste não declarou cobertura",
        "not_run": "não rodou: não havia candidato para atacar",
        "fold_caption": (
            "Quedas pares (azul) e ímpares (coral), dobradas no candidato e em médias, a partir do "
            "run.json."
        ),
        "fold_PASS": (
            "odd_even PASS: as profundidades ímpares e pares concordam dentro do limite do teste "
            "(nenhuma diferença além dele foi medida)."
        ),
        "fold_FAIL": (
            "odd_even FAIL: as profundidades ímpares e pares diferem mais do que o limite do "
            "teste. Uma causa possível são duas estrelas que se eclipsam uma de cada vez; o "
            "desenho mostra essa possibilidade, não algo que o teste estabelece."
        ),
        "fold_other": (
            "odd_even {status}: o teste não conseguiu decidir se as profundidades diferem."
        ),
        "curtain_story": (
            "Uma parte dos dados fica escondida atrás da cortina. Olhando só os outros anos, o "
            "teste tenta achar as quedas de novo sozinho; se consegue, prevê onde elas devem cair "
            "no ano escondido. A cortina só abre se as verificações feitas antes da leitura "
            "passarem; aí são medidos os lugares previstos, as faixas em volta deles e alguns "
            "lugares de controle."
        ),
        "curtain_real": (
            "Nesta execução o teste holdout_by_year escondeu um ano de observação por vez. Em cada "
            "rodada ele fez a sua própria busca nos outros anos (não usa o cartão da cena 3) e, "
            "se essa busca permitiu, previu onde as quedas deviam cair no ano escondido. Antes de "
            "ler, a rodada verifica a previsão (por exemplo, se o horário é preciso o bastante); "
            "só uma rodada cujas verificações passaram leu o ano escondido: tirou a tendência "
            "lenta daquele ano uma vez e mediu as janelas previstas das quedas, as faixas em "
            "volta delas e janelas de controle. Uma rodada pode parar em qualquer passo anterior, "
            "sem lê-lo. A cortina só "
            "abre sobre um ano que foi lido. Os anos escondidos são parte da mesma curva "
            "sintética, e nada foi trancado antes. holdout_by_year: {status} ({coverage})."
        ),
        "curtain_pass": (
            "PASS: em pelo menos um ano escondido apareceu uma queda forte o bastante onde os "
            "outros anos previram, e nenhum ano escondido falhou (outros anos podem não ter dado "
            "resposta)."
        ),
        "curtain_fail": (
            "FAIL: em pelo menos um ano escondido que foi lido, nenhuma queda forte o bastante "
            "apareceu onde os outros anos previram."
        ),
        "curtain_undecided": "Nenhum ano escondido deu resposta: a cortina não decidiu nada.",
        "hidden_year": "ano escondido {year}: {status}",
        "round_read": (
            "ano escondido {year}: {status}, lido; {with_data} de {predicted} janelas previstas "
            "tinham dados"
        ),
        "round_unread": "ano escondido {year}: {status}, parou antes de ler o ano escondido",
        "seal_story": {
            "SURVIVED": (
                "Ninguém conseguiu derrubar o palpite. Ele SOBREVIVEU (SURVIVED), por enquanto. "
                "Amanhã alguém pode tentar de novo."
            ),
            "REFUTED": "Um ataque derrubou o palpite. Ele foi REFUTADO (REFUTED).",
            "WEAKENED": "O palpite aguentou, com um aviso: ENFRAQUECIDO (WEAKENED).",
            "INCONCLUSIVE": (
                "Os testes não conseguiram decidir: INCONCLUSIVO (INCONCLUSIVE), sem veredito "
                "para nenhum lado."
            ),
        },
        "seal_real": (
            "A classe vem do código dos testes, não desta animação; o motivo escrito pelo código "
            "está em Detalhes técnicos."
        ),
        "seal_code": "valor no run.json: {klass}",
        "light": {
            "held": "aguentou",
            "broke": "quebrou",
            "undecided": "não decidiu",
            "not_run": "não rodou",
        },
        "seal_expected": "O expected.json diz {expected}: {verdict}.",
        "seal_match": "como esperado",
        "seal_mismatch": "DEMO MISMATCH",
        "seal_unchecked": "não checado nesta semente",
        "side_title": "Os cinco cenários lado a lado",
        "side_head": ("cenário", "classe", "esperada", "checagem"),
        "events": "O que aconteceu nesta execução",
        "ev_data": "dados: {n} medidas, {k} setores, anos {years}",
        "ev_search": "busca: {found}",
        "ev_guess": "candidato para os testes: {tested} (sem tranca)",
        "ev_test": "teste {name}: {status} ({coverage})",
        "ev_curtain": "holdout_by_year: {status}; {rounds}",
        "ev_seal": "classe: {klass}{expected}",
        "no_rounds": "nenhuma rodada de ano escondido registrada",
        "noscript": "Sem script, as seis cenas aparecem uma abaixo da outra.",
    },
}

# What each scenario injects, by kind, formatted from ``refute.demo.INJECTED_VALUES`` (the values
# run.json records); the English templates give ``refute.demo.INJECTED`` back exactly.
INJECTED_TEXT = {
    "en": {
        "transit": (
            "a transit-like dip: period {period_days:g} d, depth {depth_ppm:g} ppm, duration "
            "{duration_hours:g} h ({truth})"
        ),
        "eb_secondary": (
            "an eclipsing binary: period {period_days:g} d, primary depth {depth_ppm:g} ppm, "
            "duration {duration_hours:g} h, and a secondary eclipse of {secondary_depth_ppm:g} "
            "ppm at phase {secondary_phase:g}"
        ),
        "eb_odd_even": (
            "an eclipsing binary: period {period_days:g} d, depth {depth_ppm:g} ppm, duration "
            "{duration_hours:g} h, odd eclipses at {odd_depth_factor:g} of the even depth"
        ),
        "blend": (
            "no signal on the target; a neighbour {neighbour_pixels:g} pixels away, at "
            "{neighbour_flux_ratio:g} of the target's flux, eclipses with period {period_days:g} "
            "d and depth {depth_ppm:g} ppm ({truth})"
        ),
        "noise": "no signal: noise and a slow trend only",
    },
    "pt-BR": {
        "transit": (
            "uma queda tipo trânsito: período {period_days:g} d, profundidade {depth_ppm:g} ppm, "
            "duração {duration_hours:g} h ({truth})"
        ),
        "eb_secondary": (
            "uma binária eclipsante: período {period_days:g} d, profundidade primária "
            "{depth_ppm:g} ppm, duração {duration_hours:g} h, e um eclipse secundário de "
            "{secondary_depth_ppm:g} ppm na fase {secondary_phase:g}"
        ),
        "eb_odd_even": (
            "uma binária eclipsante: período {period_days:g} d, profundidade {depth_ppm:g} ppm, "
            "duração {duration_hours:g} h, eclipses ímpares com {odd_depth_factor:g} da "
            "profundidade dos pares"
        ),
        "blend": (
            "nenhum sinal no alvo; uma vizinha a {neighbour_pixels:g} pixels, com "
            "{neighbour_flux_ratio:g} do fluxo do alvo, eclipsa com período {period_days:g} d e "
            "profundidade {depth_ppm:g} ppm ({truth})"
        ),
        "noise": "nenhum sinal: só ruído e uma tendência lenta",
    },
}

# Each test of the plan, as a question a newcomer can follow (what the test's code checks).
QUESTIONS = {
    "en": {
        "snr": "Was it just noise? The dip's depth must stand well above its uncertainty.",
        "odd_even": (
            "Two stars eclipsing in turn? The odd and even dips must not differ in depth by more "
            "than the test's limit."
        ),
        "secondary_eclipse": "Is there a second dip halfway between (a glowing companion star)?",
        "plausibility": (
            "Do the dip's depth and length fit an object passing in front of this star?"
        ),
        "centroid_shift": "Does the dip's light come from this star, or from a spot beside it?",
        "aperture_depth": (
            "Does the dip get deeper in a larger photo window (light from another star)?"
        ),
        "nearby_contamination": "Could a neighbour star in the catalogue make this dip?",
        "period_alias": "Is it a dip, or just a smooth wave at the same period?",
        "systematics": (
            "Did the camera blink? (momentum dumps, raw versus corrected light, background)"
        ),
        "holdout_by_year": "Does the dip come back where the other years predict? (scene 5)",
    },
    "pt-BR": {
        "snr": "E se foi só barulho? A profundidade da queda tem que ficar bem acima da incerteza.",
        "odd_even": (
            "E se forem duas estrelas que se eclipsam uma de cada vez? As quedas ímpares e pares "
            "não podem diferir em profundidade mais do que o limite do teste."
        ),
        "secondary_eclipse": (
            "Tem uma segunda queda no meio do caminho (uma estrela companheira que brilha)?"
        ),
        "plausibility": (
            "A profundidade e a duração da queda cabem num objeto passando na frente desta estrela?"
        ),
        "centroid_shift": "A luz da queda vem desta estrela ou de um ponto ao lado?",
        "aperture_depth": (
            "A queda fica mais funda numa janela de foto maior (luz de outra estrela)?"
        ),
        "nearby_contamination": "E se a sombra veio de uma estrela vizinha do catálogo?",
        "period_alias": "É uma queda mesmo, ou só uma onda suave no mesmo período?",
        "systematics": (
            "E se foi a câmera do telescópio que piscou? (ajustes de rotação, luz bruta contra "
            "corrigida, fundo do céu)"
        ),
        "holdout_by_year": "A queda volta onde os outros anos preveem? (cena 5)",
    },
}

# Each test of the plan by a plain-language name, shown first on its shield in scene 4 (STOPA-V0521,
# item 1 b): a short form of its question above, which says what the test's code checks; the code
# name, status and coverage stay beside it.
PLAIN_NAMES = {
    "en": {
        "snr": "Was it just noise?",
        "odd_even": "Two stars dancing?",
        "secondary_eclipse": "A second dip halfway?",
        "plausibility": "Do its size and length fit?",
        "centroid_shift": "Did the light move?",
        "aperture_depth": "Deeper in a wider view?",
        "nearby_contamination": "A neighbour star?",
        "period_alias": "Just a smooth wave?",
        "systematics": "Did the camera blink?",
        "holdout_by_year": "Back where predicted?",
    },
    "pt-BR": {
        "snr": "Foi barulho?",
        "odd_even": "Duas estrelas dançando?",
        "secondary_eclipse": "Uma segunda queda no meio?",
        "plausibility": "O tamanho e a duração cabem?",
        "centroid_shift": "A luz mudou de lugar?",
        "aperture_depth": "Mais funda numa janela maior?",
        "nearby_contamination": "Estrela vizinha?",
        "period_alias": "Só uma onda suave?",
        "systematics": "A câmera piscou?",
        "holdout_by_year": "Voltou onde foi previsto?",
    },
}

# The class on the seal (STOPA-V0521, item 1 c): the English pages show Refute's code value; the
# Brazilian Portuguese pages show the class in Portuguese, with the code value beside it in smaller
# text. The only place where these words are defined.
CLASS_WORDS = {
    "en": {
        "SURVIVED": "SURVIVED",
        "REFUTED": "REFUTED",
        "WEAKENED": "WEAKENED",
        "INCONCLUSIVE": "INCONCLUSIVE",
    },
    "pt-BR": {
        "SURVIVED": "SOBREVIVEU",
        "REFUTED": "REFUTADO",
        "WEAKENED": "ENFRAQUECIDO",
        "INCONCLUSIVE": "INCONCLUSIVO",
    },
}

# Short names of the scenarios.
SCENARIO_NAMES = {
    "en": {
        "planet": "a planet-like transit",
        "eb_secondary": "an eclipsing binary with a secondary eclipse",
        "eb_odd_even": "an eclipsing binary with unequal odd and even eclipses",
        "blend": "a neighbour star's eclipse (a blend)",
        "noise": "noise only (no signal)",
    },
    "pt-BR": {
        "planet": "um trânsito tipo planeta",
        "eb_secondary": "uma binária eclipsante com eclipse secundário",
        "eb_odd_even": "uma binária eclipsante com eclipses ímpares e pares diferentes",
        "blend": "o eclipse de uma estrela vizinha (uma mistura)",
        "noise": "só ruído (sem sinal)",
    },
}

STATUS_GLOSS = {
    "en": {
        "PASS": "held: its check found nothing against the guess",
        "FAIL": "broke: its check found something against the guess",
        "INCONCLUSIVE": "could not decide",
    },
    "pt-BR": {
        "PASS": "aguentou: a checagem não achou nada contra o palpite",
        "FAIL": "quebrou: a checagem achou algo contra o palpite",
        "INCONCLUSIVE": "não deu para decidir",
    },
}
