import json, collections, pathlib, subprocess, csv, argparse

ROOT = pathlib.Path(__file__).parent
U = ["Indeterminate", "Not assessable"]
G = {}


def node(i, a, q, scale, opts, field=None, conditional=False):
    return dict(
        node_id=i,
        attribute=a,
        question=q,
        magnification=scale,
        answer_type="single_choice",
        answer_options=list(opts) + U,
        report_field=field,
        role="conditional_observation" if conditional else "observation",
        answer=None,
        next_question={},
        report_evidence=None,
        visual_evidence=None,
        supervision="candidate_report" if field else "visual_only_until_report_evidence_found",
    )


def build(organ, projects, branches, common, finals):
    # Branch selector is morphological; branch-specific paths rejoin shared characterization. No disease labels route the graph.
    nodes = {}
    prefix = organ[0].upper()
    start = prefix + "00"
    end = prefix + "99"
    stop = prefix + "98"

    def add(n):
        nodes[n["node_id"]] = n
        return n

    selector = add(
        node(
            start,
            "tumor_architecture",
            "What is the dominant observable tissue growth pattern?",
            "5x",
            branches.keys(),
        )
    )
    selector["next_question"] = {
        **{x: seq[0][0] for x, seq in branches.items()},
        **{x: stop for x in U},
    }

    def chain(seq, tail):
        for j, (i, a, q, scale, opts, field, cond) in enumerate(seq):
            n = add(node(i, a, q, scale, opts, field, cond))
            nxt = seq[j + 1][0] if j + 1 < len(seq) else tail
            n["next_question"] = {x: nxt for x in n["answer_options"]}
            if not cond:
                n["next_question"].update({x: stop for x in U})

    for route, seq in branches.items():
        chain(seq, common[0][0] if common else end)
    chain(common, end)
    # Terminal answer depends on accumulated evidence, never automatically from route or TCGA project.
    for i, opts, q in [
        (
            end,
            finals,
            "Which provisional morphology-based diagnosis is best supported by the observed evidence?",
        ),
        (
            stop,
            ["Insufficient morphological evidence"],
            "Is the available morphology sufficient for a diagnostic conclusion?",
        ),
    ]:
        add(
            dict(
                node_id=i,
                attribute="morphological_diagnosis" if i == end else "diagnostic_sufficiency",
                question=q,
                magnification="multi-scale",
                answer_type="single_choice",
                answer_options=opts + (["Other morphology", "Indeterminate"] if i == end else []),
                role="terminal",
                answer=None,
                next_question={
                    x: None
                    for x in opts + (["Other morphology", "Indeterminate"] if i == end else [])
                },
                report_field="histological_type" if i == end else None,
                report_evidence=None,
                visual_evidence=None,
                supervision="requires_visual_validation",
            )
        )
    # Meaningful secondary routes: branch by observed presence, skip irrelevant follow-up, uncertainty stops only essential observations.
    G[organ] = dict(
        version="3.0",
        organ=organ,
        tcga_projects=projects,
        start_node=start,
        nodes=nodes,
        policy={
            "report_missing": None,
            "visual_unknown": ["Indeterminate", "Not assessable"],
            "terminal_rule": "Use observed evidence only; if insufficient select Indeterminate. Never infer missing findings from diagnosis or TCGA project.",
            "report_scope": "Candidate case-level supervision; verify slide/ROI correspondence.",
            "sampling": "Absent means adequately assessed and not observed; not assessable means relevant tissue or sampling unavailable.",
        },
    )


def S(i, a, q, m, opts, f=None, c=False):
    return (i, a, q, m, opts, f, c)


P = ["Present", "Absent"]
score = ["1", "2", "3"]
diff = ["Well differentiated", "Moderately differentiated", "Poorly differentiated"]
atyp = ["Mild", "Moderate", "Marked"]
mit = ["Not observed", "Observed"]
build(
    "Breast",
    ["BRCA"],
    {
        "Irregular glands or nests in stroma": [
            S(
                "B11",
                "stromal_invasion",
                "Is stromal invasion visible?",
                "10x–20x",
                P,
                "stromal_invasion",
            ),
            S(
                "B12",
                "tubule_score",
                "What is the tubule formation score?",
                "10x–20x",
                score,
                "tubule_score",
                True,
            ),
            S(
                "B13",
                "nuclear_score",
                "What is the invasive tumor nuclear pleomorphism score?",
                "20x–40x",
                score,
                "nuclear_score",
                True,
            ),
            S(
                "B14",
                "mitotic_score",
                "What is the calibrated mitotic score?",
                "40x",
                score,
                "mitotic_score",
                True,
            ),
        ],
        "Discohesive cells or single files": [
            S("B21", "single_file_growth", "Is single-file infiltration visible?", "10x–20x", P),
            S(
                "B22",
                "stromal_invasion",
                "Is stromal invasion visible?",
                "10x–20x",
                P,
                "stromal_invasion",
            ),
        ],
        "Duct-confined epithelial proliferation": [
            S(
                "B31",
                "dcis_architecture",
                "What is the predominant intraductal pattern?",
                "10x",
                ["Solid", "Cribriform", "Papillary", "Micropapillary", "Mixed"],
            ),
            S(
                "B32",
                "stromal_invasion",
                "Is stromal invasion visible?",
                "10x–20x",
                P,
                "stromal_invasion",
            ),
        ],
        "Mucin-rich extracellular pools": [
            S(
                "B41",
                "mucinous_growth",
                "Are epithelial clusters suspended in extracellular mucin?",
                "10x–20x",
                P,
            ),
            S(
                "B42",
                "stromal_invasion",
                "Is stromal invasion visible?",
                "10x–20x",
                P,
                "stromal_invasion",
            ),
        ],
        "Spindle or squamoid epithelial regions": [
            S(
                "B51",
                "metaplastic_morphology",
                "Which unusual morphology predominates?",
                "20x",
                ["Spindle", "Squamoid", "Mixed", "Neither"],
            )
        ],
        "Syncytial sheets with lymphoid infiltrate": [
            S(
                "B61",
                "lymphoid_background",
                "Is prominent lymphoid infiltration visible?",
                "10x–20x",
                P,
            ),
            S("B62", "nuclear_atypia", "What is the degree of nuclear atypia?", "40x", atyp),
        ],
        "Other assessable architecture": [
            S("B71", "nuclear_atypia", "What is the degree of nuclear atypia?", "40x", atyp)
        ],
    },
    [
        S("B80", "dcis", "Is a ductal in situ component visible?", "10x–20x", P, "dcis", True),
        S(
            "B81",
            "lymphovascular_invasion",
            "Is lymphovascular invasion visible?",
            "20x–40x",
            P,
            "lymphovascular_invasion",
            True,
        ),
    ],
    [
        "Invasive breast carcinoma NST morphology",
        "Lobular carcinoma morphology",
        "DCIS morphology",
        "Mucinous carcinoma morphology",
        "Metaplastic carcinoma-like morphology",
        "Carcinoma with medullary pattern",
    ],
)
build(
    "Lung",
    ["LUAD", "LUSC"],
    {
        "Glandular or acinar structures": [
            S(
                "L11",
                "growth_pattern",
                "Which glandular growth pattern predominates?",
                "10x",
                ["Acinar", "Papillary", "Micropapillary", "Mixed"],
                "growth_pattern",
            ),
            S("L12", "glandular_formation", "Are true glandular lumina visible?", "20x", P),
        ],
        "Alveolar lining growth": [
            S("L21", "growth_pattern", "Is lepidic growth visible?", "10x", P, "growth_pattern"),
            S(
                "L22",
                "invasive_growth",
                "Is destructive stromal invasion visible?",
                "10x–20x",
                P,
                None,
                True,
            ),
        ],
        "Solid nests with squamoid morphology": [
            S(
                "L31",
                "keratinization",
                "Is keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
            S("L32", "intercellular_bridges", "Are intercellular bridges visible?", "40x", P),
        ],
        "Solid sheets without clear differentiation": [
            S("L41", "glandular_formation", "Are glandular lumina visible?", "20x", P),
            S(
                "L42",
                "keratinization",
                "Is keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
            S(
                "L43",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
        ],
        "Mixed glandular and squamoid regions": [
            S("L51", "glandular_formation", "Are true glandular lumina visible?", "20x", P),
            S(
                "L52",
                "keratinization",
                "Is keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
        ],
        "Other assessable architecture": [
            S(
                "L61",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            )
        ],
    },
    [
        S("L80", "necrosis", "Is tumor necrosis visible?", "10x–20x", P, "necrosis", True),
        S(
            "L81",
            "mitotic_activity",
            "Are mitotic figures observed?",
            "40x",
            mit,
            "mitotic_activity",
            True,
        ),
        S(
            "L82",
            "pleural_invasion",
            "Is definite pleural invasion visible on H&E?",
            "5x–20x",
            P,
            "pleural_invasion",
            True,
        ),
        S(
            "L83",
            "vascular_invasion",
            "Is blood vessel invasion visible?",
            "20x–40x",
            P,
            "vascular_invasion",
            True,
        ),
        S(
            "L84",
            "differentiation",
            "What is the morphology-based differentiation category, if applicable?",
            "multi-scale",
            diff,
            "differentiation",
            True,
        ),
    ],
    [
        "Adenocarcinoma morphology",
        "Squamous cell carcinoma morphology",
        "Mixed glandular and squamous morphology",
        "Poorly differentiated carcinoma, lineage unresolved",
    ],
)
build(
    "Brain",
    ["LGG", "GBM"],
    {
        "Diffuse infiltrative fibrillary growth": [
            S("B11", "infiltrative_growth", "Is infiltration of native brain visible?", "10x", P),
            S(
                "B12",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
        ],
        "Round nuclei with perinuclear clearing": [
            S("B21", "perinuclear_halo", "Are perinuclear halos prominent?", "20x", P),
            S(
                "B22",
                "branching_capillaries",
                "Are delicate branching capillaries visible?",
                "20x",
                P,
            ),
        ],
        "Dense pleomorphic cellular sheets": [
            S(
                "B31",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
            S(
                "B32",
                "hypercellularity",
                "Is cellularity increased relative to native tissue?",
                "20x",
                P,
                "hypercellularity",
            ),
        ],
        "Necrosis-dominant tumor region": [
            S(
                "B41",
                "pseudopalisading",
                "Is pseudopalisading around necrosis visible?",
                "10x–20x",
                P,
            ),
            S(
                "B42",
                "nuclear_atypia",
                "What is the degree of nuclear atypia in viable tumor?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
        ],
        "Mixed fibrillary and round-cell morphology": [
            S("B51", "infiltrative_growth", "Is infiltration of native brain visible?", "10x", P),
            S("B52", "perinuclear_halo", "Are perinuclear halos prominent?", "20x", P),
        ],
        "Other assessable architecture": [
            S(
                "B61",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            )
        ],
    },
    [
        S(
            "B80",
            "mitotic_activity",
            "Are mitotic figures observed?",
            "40x",
            mit,
            "mitotic_activity",
            True,
        ),
        S("B81", "necrosis", "Is tumor necrosis visible?", "10x", P, "necrosis", True),
        S(
            "B82",
            "microvascular_proliferation",
            "Is microvascular proliferation visible?",
            "20x–40x",
            P,
            "microvascular_proliferation",
            True,
        ),
    ],
    [
        "Diffuse glioma with astrocytic morphology",
        "Diffuse glioma with oligodendroglial morphology",
        "Diffuse glioma with mixed morphology",
        "Diffuse glioma with high-grade morphology",
        "Glioblastoma-like morphology (not integrated WHO diagnosis)",
    ],
)
build(
    "Uterus",
    ["UCEC", "UCS"],
    {
        "Crowded glandular structures": [
            S(
                "U11",
                "glandular_growth",
                "What glandular architecture predominates?",
                "10x",
                [
                    "Back-to-back glands",
                    "Cribriform or confluent glands",
                    "Mixed glandular and solid",
                ],
                "glandular_growth",
            ),
            S(
                "U12",
                "solid_growth",
                "What proportion of tumor is nonsquamous solid growth?",
                "5x–10x",
                ["At most 5%", "More than 5% to 50%", "More than 50%"],
                None,
                True,
            ),
        ],
        "Complex papillary or micropapillary structures": [
            S(
                "U21",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
            S(
                "U22",
                "papillary_architecture",
                "Are complex branching papillae visible?",
                "10x–20x",
                P,
            ),
        ],
        "Tubulocystic or clear-cell-rich structures": [
            S("U31", "clear_cell_morphology", "Are clear or hobnail cells visible?", "20x–40x", P)
        ],
        "Mixed epithelial and malignant spindle-cell regions": [
            S(
                "U41",
                "sarcomatous_component",
                "Is a malignant mesenchymal component visible?",
                "10x–20x",
                P,
                "sarcomatous_component",
            ),
            S(
                "U42",
                "heterologous_elements",
                "Are heterologous mesenchymal elements visible?",
                "20x",
                P,
                "heterologous_elements",
                True,
            ),
        ],
        "Solid epithelial sheets": [
            S(
                "U51",
                "glandular_growth",
                "Are residual glandular structures visible?",
                "10x–20x",
                P,
                "glandular_growth",
            ),
            S(
                "U52",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            ),
        ],
        "Other assessable architecture": [
            S(
                "U61",
                "nuclear_atypia",
                "What is the degree of nuclear atypia?",
                "40x",
                atyp,
                "nuclear_atypia",
            )
        ],
    },
    [
        S(
            "U80",
            "myometrial_invasion",
            "Is myometrial invasion visible?",
            "5x–20x",
            P,
            "myometrial_invasion",
            True,
        ),
        S(
            "U81",
            "lymphovascular_invasion",
            "Is lymphovascular invasion visible?",
            "20x–40x",
            P,
            "lymphovascular_invasion",
            True,
        ),
        S(
            "U82",
            "mitotic_activity",
            "Are mitotic figures observed?",
            "40x",
            mit,
            "mitotic_activity",
            True,
        ),
    ],
    [
        "Endometrioid carcinoma morphology",
        "Serous carcinoma-like morphology",
        "Clear cell carcinoma-like morphology",
        "Carcinosarcoma-like morphology",
        "Poorly differentiated epithelial malignancy",
    ],
)
build(
    "Esophagus",
    ["ESCA"],
    {
        "Infiltrative glandular structures": [
            S(
                "E11",
                "glandular_formation",
                "Are malignant glandular lumina visible?",
                "10x–20x",
                P,
            ),
            S(
                "E12",
                "columnar_mucosa",
                "Is adjacent columnar-lined mucosa visible?",
                "10x–20x",
                P,
                None,
                True,
            ),
        ],
        "Keratinizing nests": [
            S(
                "E21",
                "keratinization",
                "Is keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
            S("E22", "intercellular_bridges", "Are intercellular bridges visible?", "40x", P),
        ],
        "Nonkeratinizing solid nests": [
            S("E31", "intercellular_bridges", "Are intercellular bridges visible?", "40x", P),
            S(
                "E32",
                "keratinization",
                "Is focal keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
        ],
        "Surface-confined epithelial atypia": [
            S(
                "E41",
                "epithelial_pattern",
                "Which epithelial morphology is present?",
                "10x–20x",
                ["Squamous", "Glandular", "Mixed"],
            ),
            S("E42", "invasion", "Is stromal invasion visible?", "10x–20x", P),
        ],
        "Mixed or poorly differentiated growth": [
            S("E51", "glandular_formation", "Are malignant glandular lumina visible?", "20x", P),
            S(
                "E52",
                "keratinization",
                "Is keratinization visible?",
                "20x–40x",
                P,
                "keratinization",
            ),
        ],
        "Other assessable architecture": [
            S("E61", "nuclear_atypia", "What is the degree of nuclear atypia?", "40x", atyp)
        ],
    },
    [
        S(
            "E80",
            "invasion_layer",
            "What is the deepest involved wall layer visible on this slide?",
            "5x–10x",
            [
                "Epithelium only",
                "Lamina propria or muscularis mucosae",
                "Submucosa",
                "Muscularis propria",
                "Adventitia",
            ],
            "invasion_layer",
            True,
        ),
        S(
            "E81",
            "perineural_invasion",
            "Is perineural invasion visible?",
            "20x–40x",
            P,
            "perineural_invasion",
            True,
        ),
        S(
            "E82",
            "lymphovascular_invasion",
            "Is lymphovascular invasion visible?",
            "20x–40x",
            P,
            "lymphovascular_invasion",
            True,
        ),
        S(
            "E83",
            "differentiation",
            "What is the morphology-based differentiation category, if applicable?",
            "multi-scale",
            diff,
            "differentiation",
            True,
        ),
    ],
    [
        "Adenocarcinoma morphology",
        "Squamous cell carcinoma morphology",
        "Intraepithelial neoplasia morphology",
        "Poorly differentiated carcinoma, lineage unresolved",
    ],
)


# Add targeted follow-ups with meaningful branch-dependent question sequences, not merely answer combinations.
def insert(o, src, answer, spec):
    g = G[o]
    ns = g["nodes"]
    old = ns[src]["next_question"][answer]
    i, a, q, m, opts, f, c = spec
    n = node(i, a, q, m, opts, f, c)
    n["next_question"] = {v: old for v in n["answer_options"]}
    ns[i] = n
    ns[src]["next_question"][answer] = i


insert(
    "Breast",
    "B11",
    "Present",
    S(
        "B15",
        "invasive_pattern",
        "Which invasive arrangement predominates?",
        "10x",
        ["Irregular glands", "Solid nests", "Mixed"],
    ),
)
insert(
    "Breast",
    "B80",
    "Present",
    S("B82", "dcis_necrosis", "Is intraductal necrosis visible?", "20x", P),
)
insert(
    "Lung",
    "L31",
    "Present",
    S(
        "L33",
        "keratin_pattern",
        "Which keratinization pattern is visible?",
        "20x–40x",
        ["Keratin pearls", "Individual cell keratinization", "Both"],
    ),
)
insert(
    "Lung",
    "L80",
    "Present",
    S(
        "L85",
        "necrosis_pattern",
        "Which necrosis pattern predominates?",
        "10x",
        ["Geographic", "Focal", "Mixed"],
    ),
)
insert(
    "Brain",
    "B81",
    "Present",
    S("B83", "pseudopalisading", "Is pseudopalisading around necrosis visible?", "10x–20x", P),
)
insert(
    "Brain",
    "B82",
    "Present",
    S(
        "B84",
        "vascular_pattern",
        "Which vascular proliferation pattern is visible?",
        "20x",
        ["Glomeruloid", "Multilayered", "Mixed"],
    ),
)
insert(
    "Uterus",
    "U80",
    "Present",
    S(
        "U83",
        "myometrial_depth",
        "What fraction of myometrial thickness is invaded, if fully represented?",
        "5x",
        ["Less than 50%", "At least 50%"],
        "myometrial_invasion",
        True,
    ),
)
insert(
    "Uterus",
    "U42",
    "Present",
    S(
        "U43",
        "heterologous_type",
        "Which heterologous morphology predominates?",
        "20x–40x",
        ["Cartilaginous", "Rhabdomyoblastic", "Osseous", "Mixed or other"],
        "heterologous_elements",
        True,
    ),
)
insert(
    "Esophagus",
    "E21",
    "Present",
    S(
        "E23",
        "keratin_pattern",
        "Which keratinization pattern is visible?",
        "20x–40x",
        ["Keratin pearls", "Individual cell keratinization", "Both"],
    ),
)
insert(
    "Esophagus",
    "E12",
    "Present",
    S(
        "E13",
        "goblet_cells",
        "Are goblet cells visible in adjacent columnar mucosa?",
        "20x",
        P,
        "barrett_mucosa",
        True,
    ),
)
# Prevent an absent invasion answer from triggering invasive grading.
G["Breast"]["nodes"]["B11"]["next_question"]["Absent"] = "B80"
G["Uterus"]["nodes"]["U41"]["next_question"]["Absent"] = "U80"
# Additional esophageal depth and glandular differentiation routes.
insert(
    "Esophagus",
    "E80",
    "Submucosa",
    S(
        "E84",
        "submucosal_interface",
        "Is the involved submucosal interface clearly represented?",
        "5x–10x",
        P,
        None,
        True,
    ),
)
insert(
    "Esophagus",
    "E80",
    "Muscularis propria",
    S(
        "E85",
        "muscle_infiltration",
        "Are tumor cells interspersed between muscularis propria bundles?",
        "10x",
        P,
        None,
        True,
    ),
)
# A negative initial invasion observation does not prove a benign lesion or DCIS.
# Required evidence must be evaluated at the terminal decision, not assumed from the route.
# Grade synthesis only after required component observations, computed separately from diagnosis path.
G["Breast"]["derived_attributes"] = {
    "nottingham_grade": {
        "requires": ["tubule_score", "nuclear_score", "mitotic_score"],
        "rule": "sum 3–5 = Grade 1; 6–7 = Grade 2; 8–9 = Grade 3; only applicable invasive tumor with calibrated scoring",
    }
}
G["Uterus"]["derived_attributes"] = {
    "figo_architectural_grade": {
        "requires": ["solid_growth", "morphological_diagnosis"],
        "rule": "Only endometrioid morphology: <=5% grade 1; >5–50% grade 2; >50% grade 3; architectural grade only, nuclear adjustment requires expert review",
    }
}
G["Brain"]["excluded_targets"] = ["Integrated WHO entity", "WHO molecular grade", "IDH", "1p/19q"]
# Document per-node applicability and report mappings; never auto-copy a legacy label.
for o, g in G.items():
    for n in g["nodes"].values():
        a = n["attribute"]
        n["report_extraction_policy"] = (
            "Explicit source quote required; normalize only if meaning matches the question. A legacy field is a retrieval hint, not an answer."
        )
        n["applicability"] = "Relevant target tissue and adequate sampling required."
        if a in [
            "pleural_invasion",
            "myometrial_invasion",
            "myometrial_depth",
            "invasion_layer",
            "stromal_invasion",
            "submucosal_interface",
            "muscle_infiltration",
        ]:
            n["applicability"] = (
                "Relevant anatomic interface must be represented; otherwise Not assessable. Pleural elastic-layer ambiguity requires ancillary review."
            )
        if a in ["mitotic_score", "tubule_score", "nuclear_score"]:
            n["applicability"] = (
                "Applicable invasive carcinoma with representative sampling; mitotic score requires calibrated field area."
            )
        if a in ["vascular_invasion", "lymphovascular_invasion", "perineural_invasion"]:
            n["applicability"] = (
                "Relevant vessels or nerves and viable tumor must be assessable; equivocal spaces are Indeterminate."
            )
        if a == "morphological_diagnosis":
            n["applicability"] = (
                "Select only when the preceding verified observations support the conclusion; otherwise Indeterminate. Subtype, grade or molecular entity must not be copied from case-level diagnosis."
            )
        if a == "tumor_architecture":
            n["selection_rule"] = (
                "Select the dominant pattern in representative viable target tissue. If multiple patterns coexist without clear dominance, select a mixed route where available or Indeterminate. This is not a disease label."
            )
# Validate graph, enumerate distinct node sequences (not answer permutations).
summary = {}
for o, g in G.items():
    ns = g["nodes"]
    reachable = set()
    paths = set()

    def dfs(i, path):
        assert i not in path, (o, i, "cycle")
        reachable.add(i)
        n = ns[i]
        assert set(n["answer_options"]) == set(n["next_question"])
        p = path + (i,)
        if n["role"] == "terminal":
            assert all(x is None for x in n["next_question"].values())
            paths.add(p)
            return
        for j in set(n["next_question"].values()):
            assert j in ns
            dfs(j, p)

    dfs(g["start_node"], ())
    assert reachable == set(ns), (o, set(ns) - reachable)
    full = [p for p in paths if ns[p[-1]]["attribute"] == "morphological_diagnosis"]
    assert all(len(p) >= 3 for p in full)
    summary[o] = {
        "nodes": len(ns),
        "architecture_routes": len(ns[g["start_node"]]["answer_options"]) - 2,
        "distinct_complete_question_sequences": len(full),
        "insufficient_evidence_sequences": len(paths) - len(full),
        "complete_length_range": [min(map(len, full)), max(map(len, full))],
    }
    slug = o.lower()
    (ROOT / "templates" / f"{slug}_template.json").write_text(
        json.dumps(g, indent=2, ensure_ascii=False)
    )
    (ROOT / "statistics" / f"{slug}_paths.json").write_text(
        json.dumps(
            [{"nodes": list(p), "terminal": ns[p[-1]]["attribute"]} for p in sorted(paths)],
            indent=2,
        )
    )

    def q(s):
        return json.dumps(s, ensure_ascii=False)

    dot = [
        "digraph G {",
        'rankdir=TB; graph [bgcolor="white", nodesep=0.25, ranksep=0.45]; node [shape=box,style="rounded,filled",fontname="DejaVu Sans",fontsize=10]; edge [fontname="DejaVu Sans",fontsize=8];',
    ]
    for i, n in ns.items():
        color = (
            "#F9DCE7"
            if n["role"] == "terminal"
            else (
                "#DBEAFE"
                if i == g["start_node"]
                else "#E8F3EC" if n["role"] == "observation" else "#F8EEDC"
            )
        )
        dot.append(
            f'{i} [label={q(i+chr(10)+n["attribute"].replace("_"," ")+chr(10)+n["magnification"])},fillcolor="{color}"];'
        )
    for i, n in ns.items():
        groups = collections.defaultdict(list)
        for a, j in n["next_question"].items():
            if j:
                groups[j].append(a)
        for j, aa in groups.items():
            # omit uncertainty exits in diagram for readability; exact JSON retains them
            if ns[j]["attribute"] == "diagnostic_sufficiency":
                continue
            lab = "All answers" if len(aa) == len(n["answer_options"]) else " / ".join(aa)
            dot.append(f"{i} -> {j} [label={q(lab)}];")
    dot.append("}")
    p = ROOT / "diagrams" / f"{slug}.dot"
    p.write_text("\n".join(dot))
    subprocess.run(["dot", "-Tsvg", str(p), "-o", str(p.with_suffix(".svg"))], check=True)
    subprocess.run(["dot", "-Tpng", str(p), "-o", str(p.with_suffix(".png"))], check=True)
(ROOT / "statistics" / "graph_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
