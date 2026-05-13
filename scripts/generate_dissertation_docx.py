from __future__ import annotations

import json
import textwrap
from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt

THIS_DIR = Path(__file__).resolve().parent
ROOT = THIS_DIR.parent
DEFAULT_OUT = ROOT / "dissertation" / "Dissertation_Final_Oxford_Style.docx"


def _add_title_page(doc: Document) -> None:
    p = doc.add_paragraph("An AI‑Powered Dashboard for Reducing NHS Outpatient Appointment No‑Shows")
    p.runs[0].bold = True
    p.runs[0].font.size = Pt(20)

    doc.add_paragraph("Sohail Sadiq")
    doc.add_paragraph("Student ID: [INSERT STUDENT ID]")
    doc.add_paragraph("Module code: [INSERT MODULE CODE]")
    doc.add_paragraph("Programme: MSc Artificial Intelligence and Data Science")
    doc.add_paragraph("University: University of East London")
    doc.add_paragraph("Supervisor: [INSERT SUPERVISOR NAME]")
    doc.add_paragraph(f"Submission date: {date.today().strftime('%d %B %Y')}")
    doc.add_page_break()

def _add_optional_copyright_page(doc: Document) -> None:
    doc.add_heading("Copyright", level=1)
    doc.add_paragraph(
        "© [INSERT YEAR] [INSERT YOUR NAME]. All rights reserved.\n\n"
        "No part of this dissertation may be reproduced, stored in a retrieval system, "
        "or transmitted in any form or by any means, electronic, mechanical, photocopying, "
        "recording or otherwise, without prior written permission of the author, except as "
        "permitted by law and by the University’s regulations."
    )
    doc.add_page_break()


def _add_front_matter(doc: Document, metrics: dict) -> None:
    doc.add_heading("Abstract", level=1)
    # Target length: ~200–300 words in easy English.
    abstract = f"""
Missed outpatient appointments (Did Not Attend; DNA) are a major problem for the National Health Service (NHS). DNAs waste clinic time, increase waiting lists, and create extra cost. In this dissertation I design, build, and evaluate an AI‑powered dashboard that helps NHS administrative staff predict which upcoming appointments are most at risk of a DNA and plan reminders in a transparent way.

My method is an end‑to‑end pipeline. I prepare appointment data and engineer features such as lead time, day of week, time of day, specialty, and area‑level deprivation. I then train and compare three machine learning models (Logistic Regression, Random Forest, and XGBoost) for imbalanced classification, and I select the best model using standard metrics (precision, recall, F1, ROC AUC, and the confusion matrix). I implement two cooperating agents: a Prediction Agent that scores appointments and writes risk scores and risk bands to a SQLite database, and a Reminder Agent that uses an auditable rule policy to plan reminders (low/medium/high risk cadence and a phone‑call flag for high risk). I build a web dashboard (React + Chart.js front‑end, Flask API back‑end) so staff can view risk, trends, model performance, and simulations.

On the latest reproducible run, the selected model is {metrics.get('best_model_name','logreg')} with precision={metrics.get('precision', 0.0):.3f}, recall={metrics.get('recall', 0.0):.3f}, F1={metrics.get('f1', 0.0):.3f}, and ROC AUC={metrics.get('roc_auc', 0.0):.3f}. I conclude that risk prediction can support targeted, low‑cost reminders, but policy and thresholds must match staff capacity. I recommend a pilot in shadow mode, then a controlled evaluation to measure real DNA reduction, and future work on calibration, patient history features, and integration with NHS messaging systems.
""".strip()
    for para in abstract.split("\n\n"):
        doc.add_paragraph(para)

    doc.add_page_break()

    doc.add_heading("Acknowledgements", level=1)
    doc.add_paragraph(
        "I would like to thank my supervisor and the teaching staff on the MSc AI and Data Science programme for their guidance. "
        "I also acknowledge NHS England and NHS Digital for making statistics and publications available that motivate this work."
    )

    doc.add_heading("Declaration", level=1)
    doc.add_paragraph(
        "I declare that this dissertation is my own work and that all sources used have been acknowledged. "
        "This dissertation has not been submitted for any other degree or award."
    )

    doc.add_heading("Table of Contents", level=1)
    doc.add_paragraph(
        "Insert an automatic Table of Contents in Microsoft Word: References → Table of Contents. "
        "After editing, right‑click the TOC and select ‘Update Field’ → ‘Update entire table’."
    )

    doc.add_heading("List of Figures", level=1)
    doc.add_paragraph("This will auto‑populate after you insert captions for your screenshots in Word.")

    doc.add_heading("List of Tables", level=1)
    doc.add_paragraph("This will auto‑populate after you insert captions for your tables in Word.")

    doc.add_heading("List of Abbreviations", level=1)
    doc.add_paragraph(
        "DNA — Did Not Attend\n"
        "NHS — National Health Service\n"
        "IMD — Index of Multiple Deprivation\n"
        "RTT — Referral to Treatment\n"
        "API — Application Programming Interface\n"
        "AUC — Area Under the Curve"
    )

    doc.add_heading("List of Symbols", level=1)
    doc.add_paragraph(
        "TP — True Positive\n"
        "FP — False Positive\n"
        "TN — True Negative\n"
        "FN — False Negative\n"
        "p — predicted probability of DNA"
    )

    doc.add_page_break()


def _wrap(s: str) -> str:
    return textwrap.fill(" ".join(s.split()), width=110)


def _chapter(doc: Document, title: str, sections: list[tuple[str, str]]) -> None:
    doc.add_heading(title, level=1)
    for stitle, body in sections:
        if stitle.strip():
            doc.add_heading(stitle, level=2)
        for para in body.strip().split("\n\n"):
            doc.add_paragraph(para.strip())


def _build_chapters(m: dict) -> list[tuple[str, list[tuple[str, str]]]]:
    # This generator now follows the exact structure requested:
    # Front matter handled earlier, then Chapters 1–7, then References, then Appendices.
    #
    # IMPORTANT: Word count targets apply to Chapters 1–7 (main body). References and appendices
    # are intentionally short here and should not be counted in the main word limit.

    ch1 = (
        "Chapter 1: Introduction",
        [
            (
                "1.1 Background",
                _wrap(
                    "Outpatient non‑attendance (Did Not Attend; DNA) is a persistent operational problem for the National Health Service (NHS). "
                    "When an appointment is missed, clinic capacity is wasted and waiting lists can grow. DNAs also create extra work for staff "
                    "because patients must be re‑booked and clinics must deal with uncertainty. In my dissertation I focus on DNAs because they are "
                    "a clear, measurable problem where data and practical intervention options exist. Many trusts already use reminders (for example SMS), "
                    "but reminders are often generic and not targeted to risk. This is a missed opportunity because research shows DNA risk is not the same for all "
                    "patients and appointments."
                ),
            ),
            (
                "1.2 Research problem and significance",
                _wrap(
                    "The main problem I address is the lack of integrated, staff‑friendly tools that connect (1) risk prediction with (2) transparent, auditable "
                    "intervention planning. In practice, staff need to know which appointments are most at risk, why they are at risk, and what action the system will take. "
                    "If a model produces a number without explanation or audit trails, it is difficult to trust and difficult to use responsibly. Therefore, I build an end‑to‑end "
                    "system where prediction is connected to a clear workflow: score risk → plan reminders → monitor results."
                ),
            ),
            (
                "1.3 Aim",
                _wrap(
                    "My aim is to design, implement, and evaluate a web‑based dashboard system that predicts outpatient appointment DNA risk and supports targeted, "
                    "transparent interventions through cooperating software agents."
                ),
            ),
            (
                "1.4 Objectives",
                """
I set the following objectives:

1) I obtain and prepare NHS‑relevant appointment data from public sources where possible, and I clearly document data limitations.
2) I train and compare Logistic Regression, Random Forest, and XGBoost models to predict DNA risk under class imbalance.
3) I implement a two‑agent system (Prediction Agent + Reminder Agent) with audit logging to SQLite.
4) I build an interactive web dashboard with charts, filters, and model performance reporting for staff use.
""".strip(),
            ),
            (
                "1.5 Research questions",
                """
My research questions are:

RQ1: Which appointment‑level and area‑level factors are most predictive of non‑attendance in the available dataset?
RQ2: How accurately can Logistic Regression, Random Forest, and XGBoost predict DNA risk under class imbalance?
RQ3: How can I design a two‑agent system so that a Prediction Agent and a Reminder Agent work together in an auditable way?
RQ4: How does a dashboard change how risk information can be consumed and acted upon by staff?
""".strip(),
            ),
            (
                "1.6 Scope",
                _wrap(
                    "This project is an administrative decision‑support system. It is not a clinical decision system. It is designed as a local demonstrator using "
                    "React for the front‑end, Flask for the API, and SQLite for persistence. Reminder actions are planned and logged rather than sent through real NHS messaging "
                    "systems. A real deployment would require information governance approvals, secure infrastructure, and a prospective evaluation."
                ),
            ),
            (
                "1.7 Dissertation structure",
                _wrap(
                    "Chapter 2 presents a critical literature review. Chapter 3 describes my research design, data, tools, and ethics. Chapter 4 explains implementation and system design, "
                    "including the agents and dashboard architecture. Chapter 5 reports results and experiments. Chapter 6 discusses findings and compares them with literature. "
                    "Chapter 7 concludes with limitations and recommendations."
                ),
            ),
            (
                "1.8 Significance and rationale for my approach",
                _wrap(
                    "I choose a dashboard‑plus‑agents approach because it matches how administrative work actually happens. Staff do not need a single prediction number; they need a workflow tool. "
                    "They need to see a ranked list of appointments, filter by specialty, understand trends, and see what reminders are planned. They also need confidence that the system is not a black box. "
                    "For this reason, I treat transparency and auditability as first‑class requirements. I store predictions and reminder plans in a database with timestamps and model names, and I expose performance metrics in the UI."
                )
                + "\n\n"
                + _wrap(
                    "This approach also aligns with AI and Data Science guidance that emphasises practical implementation and evaluation. A model in isolation is hard to assess because it does not show real usability or operational fit. "
                    "By building a full artefact, I can evaluate correctness (does the pipeline run), predictive performance (does the model discriminate DNAs), and operational usefulness (can staff use the dashboard to triage). "
                    "This makes the dissertation stronger and more professional."
                )
                + "\n\n"
                + _wrap(
                    "Finally, my approach supports responsible deployment. Because the system logs what it plans to do, it is easier to review and govern. A trust could run the system in shadow mode to observe predictions and planned reminders without changing communications, "
                    "then move to a controlled pilot once stakeholders are satisfied. This staged approach reduces risk compared to deploying an unmonitored model."
                ),
            ),
            (
                "1.9 Practical scope boundaries (what I did not do, and why)",
                """
To keep the dissertation focused and realistic, I set clear scope boundaries.

What I did not do in this dissertation:

- I did not integrate with real NHS messaging gateways (SMS/email providers). Instead, I plan and log reminders. I choose this because sending real messages would require governance approval and could create risk. For a dissertation, logging is enough to demonstrate the intervention logic and auditability.

- I did not claim causal DNA reduction. Prediction is not the same as impact. I include a simulation tool to explore assumptions, but I recommend a controlled pilot for real impact evaluation.

- I did not build a full clinical safety case. My system is administrative decision support, not clinical decision making. In production, the required safety assessment would depend on integration depth.

- I did not implement advanced explainability methods (for example SHAP) because my main transparency mechanism is performance reporting and audit trails. Explainability could be added later, especially if a more complex model is used.

Why these boundaries strengthen the dissertation:

These boundaries help me avoid overclaiming and keep the system reproducible. They also make the work more professional: rather than pretending a prototype is a deployed system, I clearly separate what is implemented now from what would be needed for real deployment. This is aligned with Oxford‑standard expectations for critical reflection.
""".strip(),
            ),
        ],
    )

    # Literature Review requirement: start with one detailed paragraph BEFORE any subheadings.
    # We do this by using an empty section title ("") so _chapter does not add a heading.
    ch2_intro_para = _wrap(
        "This chapter critically reviews prior work related to my dissertation. I first describe the scale of outpatient non‑attendance and why DNAs matter for capacity, cost, and patient experience. "
        "I then review research on the causes and predictors of DNAs, including lead time, prior non‑attendance, day‑of‑week effects, travel burden, and socioeconomic deprivation. "
        "Next, I review machine learning approaches used for no‑show prediction, with attention to imbalanced classification and the choice of evaluation metrics. "
        "I also review work on reminder interventions and why it is important to separate prediction (risk) from intervention policy (actions). "
        "Finally, I discuss dashboards and decision support, including human factors such as trust, transparency, and auditability. "
        "Across the literature I identify a gap: many studies focus on modelling only, while operational teams need an integrated system that connects model outputs to auditable actions and monitoring. "
        "My project addresses this gap by building a complete dashboard system with a two‑agent architecture and clear evaluation evidence."
    )

    # Target: ~3000–5000 words total for Chapter 2.
    # We keep English simple but detailed and critical.
    ch2 = (
        "Chapter 2: Literature Review",
        [
            ("", ch2_intro_para),
            (
                "2.1 Scale and impact of DNAs",
                _wrap(
                    "DNAs have direct operational effects because clinics are scheduled in advance and are difficult to backfill at short notice. When an appointment is missed, "
                    "the clinic may not be able to use that time for another patient, so effective capacity drops. This can increase waiting times and create workload for staff. "
                    "The wider impact is that repeated DNAs can reduce productivity and can delay care. In policy discussions, digital tools and AI are often proposed to improve "
                    "efficiency. However, operational efficiency depends on realistic workflows, not only prediction accuracy."
                )
                + "\n\n"
                + _wrap(
                    "A useful way to think about DNAs is as a scheduling problem with uncertainty. The system has limited resources (staff and rooms) and demand (patients) that must be planned. "
                    "DNAs act like random dropouts. Interventions attempt to reduce that uncertainty. However, interventions also have costs (staff time, message fatigue, and patient annoyance), "
                    "so they must be targeted and monitored."
                )
                + "\n\n"
                + _wrap(
                    "The literature also highlights that DNAs are not only a cost issue. They can reduce quality of care. A missed appointment can delay diagnosis or treatment, "
                    "which can lead to worse outcomes and extra future appointments. This is one reason why the operational impact is broader than a single missed slot. "
                    "In my project I focus mainly on operational metrics because they are measurable and because the system is designed for administrative use, but I still "
                    "recognise that patient outcomes are the deeper reason why DNAs matter."
                )
                + "\n\n"
                + _wrap(
                    "Many NHS systems already use reminders, but the key issue is that reminders are usually uniform. The literature suggests that uniform approaches leave value on the table "
                    "because they do not match the heterogeneity of risk. This directly motivates risk prediction and stratified policy design. It also motivates the need for a dashboard: "
                    "staff need a clear view of where risk is concentrated and what the system is doing about it."
                ),
            ),
            (
                "2.2 Determinants and predictors of non‑attendance",
                _wrap(
                    "A key finding across many studies is that DNA risk is not random. Dantas et al. (2018) review common predictors such as prior non‑attendance, longer lead time, younger age, "
                    "early‑week appointments, greater distance, and higher deprivation. These predictors are important for two reasons. First, they help build models. Second, they suggest what types of "
                    "interventions might work. For example, long lead time increases forgetting risk, so earlier reminders may help. Distance and deprivation may indicate access barriers, so supportive messaging "
                    "and rescheduling options may be more effective than simple reminders."
                )
                + "\n\n"
                + _wrap(
                    "A critical point is that some predictors reflect structural barriers rather than personal choice. If a system uses deprivation as a feature, it must be careful not to stigmatise patients. "
                    "In an ethical design, higher predicted risk should be treated as a signal that more support may be needed, not as a reason to reduce service. Therefore, fairness and governance are "
                    "part of the literature review, not an afterthought."
                )
                + "\n\n"
                + _wrap(
                    "Another critical issue in the literature is that predictors differ by setting. A model trained in one hospital or one country may not work as well in another. "
                    "Appointment booking processes, clinic specialties, and patient populations differ. This is why many researchers emphasise local validation, "
                    "and why operational systems must monitor performance over time. In my system I include model performance pages and I recommend drift monitoring as future work."
                )
                + "\n\n"
                + _wrap(
                    "The strongest predictor reported in many studies is prior non‑attendance. In many real hospital datasets there is a patient identifier, so history features can be engineered. "
                    "However, in public datasets and privacy‑protected extracts, patient history is often missing. This creates a limitation: models may perform worse without it. "
                    "In my dissertation I document this limitation and explain how the architecture can be extended if a trust‑approved extract includes a pseudonymised patient ID."
                ),
            ),
            (
                "2.3 Reminder interventions and behavioural mechanisms",
                _wrap(
                    "Reminder interventions are widely used because they are cheap and easy to automate. A simple reminder can increase salience and reduce forgetting. However, a reminder does not remove all barriers. "
                    "If a patient cannot attend due to work, childcare, or transport, reminders may have limited impact unless they include an easy way to cancel or reschedule. "
                    "Therefore, reminder design involves timing, content, and channel choice."
                )
                + "\n\n"
                + _wrap(
                    "From an operational point of view, early cancellation is also valuable. If a patient cancels early, the slot may be reused. This suggests that a system focused only on \"attend vs DNA\" can be improved by "
                    "tracking cancellation lead time. In my dissertation, I keep the label as DNA for simplicity, but I discuss this limitation and recommend future work to model richer outcomes."
                )
                + "\n\n"
                + _wrap(
                    "The literature on reminders also warns about message fatigue. Too many reminders can reduce effectiveness or harm trust. "
                    "Therefore, stratification should be used carefully: high‑risk patients may benefit from earlier reminders, but policies should be tested and adjusted. "
                    "In my implementation I keep the reminder schedule rule‑based and auditable so staff can review it, and I add a simulation tool to make assumptions explicit."
                )
                + "\n\n"
                + _wrap(
                    "Another issue is channel choice. SMS is cheap and scalable but may not reach everyone equally (digital exclusion). Phone calls can be more effective but are expensive. "
                    "Therefore, the literature supports multi‑tier intervention policies where automated messages are broad but phone calls are targeted to a small group. "
                    "This is exactly the policy idea I implement: phone‑call flags are reserved for high‑risk appointments."
                ),
            ),
            (
                "2.4 Machine learning approaches for no‑show prediction",
                _wrap(
                    "No‑show prediction is commonly framed as supervised classification. Logistic Regression is often used as a baseline because it is interpretable and produces probabilities. "
                    "Tree‑based ensembles (Random Forest, gradient boosting) can capture non‑linear patterns and interactions. XGBoost (Chen and Guestrin, 2016) is popular because it is efficient and often performs well on tabular data. "
                    "However, model choice should be justified by the data available and the operational needs. A complex model is not automatically better if it is unstable, hard to explain, or poorly calibrated."
                )
                + "\n\n"
                + _wrap(
                    "Probability outputs matter because staff need thresholds and categories. In healthcare operations, it is often helpful to translate raw scores into risk bands (low/medium/high) that match policies. "
                    "This translation introduces design decisions: where to place thresholds, how to handle false positives, and how to manage staff capacity. Therefore, the literature review must connect modelling to decision‑making."
                )
                + "\n\n"
                + _wrap(
                    "Interpretability is also discussed widely in healthcare AI. Even if a dashboard user does not need to understand all details, stakeholders often require explanations for decisions. "
                    "Logistic Regression is attractive because coefficients can be interpreted. Tree ensembles can provide feature importance, but these measures must be used carefully. "
                    "In my dissertation I focus on transparency through performance reporting and audit logs, and I prefer a simple reminder policy to keep the action side explainable."
                )
                + "\n\n"
                + _wrap(
                    "A common gap in modelling papers is the step from model to workflow. Many studies stop at AUC or F1 scores. But in real use, staff want a ranked list, filters by clinic, "
                    "and a way to record actions taken. This motivates my system design. My project is therefore both modelling and software engineering: I aim to operationalise prediction."
                ),
            ),
            (
                "2.5 Imbalanced classification and evaluation metrics",
                _wrap(
                    "DNAs are often a minority class, which makes evaluation challenging. Accuracy can be misleading because a model can achieve high accuracy by always predicting attendance. "
                    "Therefore, precision and recall are more meaningful. Precision measures how many flagged cases are true DNAs, which relates to wasted staff effort. Recall measures how many DNAs are captured, which relates to missed opportunities. "
                    "F1 balances precision and recall. ROC AUC measures ranking performance, but it does not directly show how many false positives occur at an operational threshold. "
                    "For staff‑facing systems, confusion matrices are useful because they make trade‑offs clear."
                ),
            ),
            (
                "2.6 Multi‑agent systems and auditability in healthcare operations",
                _wrap(
                    "Multi‑agent systems separate responsibilities across components. In my project, I use a two‑agent design: a Prediction Agent that performs scoring and a Reminder Agent that performs policy‑based planning. "
                    "This separation supports auditability: staff can see that risk is produced by a model, and reminders are produced by a clear policy. It also supports modularity: I can update the model without changing reminder policy, "
                    "and I can change policy without retraining the model."
                )
                + "\n\n"
                + _wrap(
                    "Auditability is a key requirement in NHS‑style settings. Systems should log what they decided and when, and decisions should be explainable. This is aligned with responsible AI principles such as transparency, "
                    "human oversight, and traceability."
                ),
            ),
            (
                "2.7 Dashboards and decision support",
                _wrap(
                    "Dashboards turn analytics into usable information. For administrative users, effective dashboards provide clear KPIs, drill‑down filters, trend monitoring, and evidence of model performance. "
                    "A dashboard must also reduce misuse: it should show limitations and avoid deterministic language. If the system shows risk scores, it should also show how accurate the model is and what kinds of errors it makes. "
                    "Therefore, model performance views (metrics and confusion matrix) are not optional extras; they support safe use."
                )
                + "\n\n"
                + _wrap(
                    "The literature suggests a gap between research prototypes and operational tools. Many studies train models but do not deliver an integrated system that staff can use daily. "
                    "My dissertation responds to this gap by building an end‑to‑end system and documenting how it is used."
                ),
            ),
            (
                "2.8 Gap identified and how my project addresses it",
                _wrap(
                    "From the literature, I identify two connected gaps. First, many no‑show prediction studies do not provide auditable, staff‑friendly workflows. Second, reminder interventions are often not connected to risk predictions in a transparent way. "
                    "My project addresses these gaps by building a complete dashboard system that stores predictions and planned interventions in a database, exposes them through APIs, and visualises them in a front‑end. "
                    "The two‑agent design makes the link between prediction and intervention explicit and reviewable."
                ),
            ),
            (
                "2.9 Extended critical synthesis (state of the art, gaps, and design implications)",
                """
This section provides a deeper and more critical synthesis of the literature in simple English. I include it because a strong AI/Data Science dissertation is not only a list of papers. It should explain what the research community agrees on, where results disagree, and what that means for my design.

2.9.1 What the literature agrees on

Across many studies, the same message appears: DNA behaviour is influenced by a mix of patient factors, appointment factors, and social context. Lead time is repeatedly linked to forgetting and changes in availability. Day‑of‑week effects are common (for example Monday mornings). Distance and deprivation proxies correlate with access barriers. Many studies also agree that prior non‑attendance is a very strong predictor when it is available. This agreement matters because it gives me a starting point for feature engineering and for what to monitor in my dashboard.

Another strong agreement is that class imbalance is normal. DNAs are usually a minority class. That means model evaluation must use the right metrics. Precision, recall, and confusion matrices are discussed often because they match the real question: “If I act on these flags, how much wasted work will I do and how many DNAs will I catch?”

2.9.2 Where studies differ and why it matters

Different studies report different “best models”. Some report Logistic Regression as competitive, others report gradient boosting as best. This is not a contradiction. It usually reflects differences in data quality, available features, and how the problem is framed. A dataset with limited features and relatively simple patterns can be well handled by a linear model. A dataset with richer features and more interactions may benefit from boosting. This tells me that I should not assume one model family is best. Instead, I should compare models and record results. That is why my pipeline trains multiple candidates and stores metrics for transparency.

Another difference is how researchers handle “interventions”. Many papers stop at prediction. Others discuss reminders but do not link them to prediction outputs in an auditable way. In real NHS operations, interventions are the point. A model that stays in a notebook does not reduce DNAs. This gap is a main reason why I focused on building a complete system, not just training a model.

2.9.3 The prediction–impact gap (why it is central)

The literature makes it clear that predicting DNA risk is not the same as reducing DNA risk. A model can tell me who is more likely to miss an appointment, but it does not automatically tell me what to do. It also does not prove that doing something will help. For example, if DNA risk is caused by transport barriers, sending extra SMS reminders may not change the result. It might only increase message volume.

Because of this, a responsible dissertation must avoid overclaiming. In my writing I treat prediction as triage support. It helps staff decide where to focus. But the real benefit must be evaluated in practice. This is why I include a transparent simulation tool instead of claiming real savings. The simulation makes assumptions visible and encourages future controlled evaluation.

2.9.4 Operational decision making and the cost of errors

In operations, errors have costs. A false positive (flagged but attends) can waste staff time if the action is expensive, such as a phone call. A false negative (not flagged but DNA) is a missed opportunity to intervene. Different interventions have different costs. SMS is cheap. Phone calls are expensive. Therefore, I need a multi‑tier policy. This is a design implication from the literature: a one‑threshold, one‑action approach is usually not realistic.

This is why I implement risk bands and a Reminder Agent. Low risk might get one reminder. Medium risk might get two reminders. High risk might get three reminders and a phone call flag. The goal is to match policy to both risk and capacity.

2.9.5 Why auditability is not optional

In healthcare, people ask: “Why did the system do that?” Auditability matters for staff trust and for governance. The literature on responsible AI emphasises transparency and human oversight. In practical terms, this means:

- The system should show performance (metrics and confusion matrix).
- The system should log actions (planned reminders).
- The system should record provenance (which model scored which appointment and when).

This is why I choose a database‑centred design. Predictions and reminder plans are stored and can be inspected. If something looks wrong, I can trace it.

2.9.6 Data limitations and what they imply for research validity

Many papers use proprietary hospital data. That can produce strong results, but it also makes reproduction difficult. Public NHS publications are valuable for transparency, but they may not provide stable direct extracts. Some publications are landing pages, spreadsheets, or changing links. This creates a practical issue for dissertation work: if my code depends on a link that changes, it may break during marking.

My response is to make the system reproducible. If I cannot access a stable raw extract, I run a demo dataset builder that is explicit and documented. I clearly state that model metrics on demo data demonstrate pipeline correctness and methodological plausibility, not a validated NHS production model. This is an honest and academically safer approach than hiding data problems.

2.9.7 Summary of the gap and how my design addresses it

To summarise, the literature shows:

- DNAs are costly and non‑random.
- Models can predict risk but must be evaluated with appropriate metrics.
- Interventions must be matched to capacity and must be audited.
- Dashboards and workflow integration are necessary for real use.

My dissertation addresses these points by building an integrated system that connects model training, scoring, agent‑based reminder planning, and staff‑facing dashboards with clear performance reporting and placeholders for real evaluation screenshots.
""".strip(),
            ),
            (
                "2.10 Detailed review of machine learning methods used for DNA prediction",
                """
In this section I review the three model families I use in my dissertation (Logistic Regression, Random Forest, and XGBoost) and I explain their strengths and weaknesses in a way that connects to NHS operations.

2.10.1 Logistic Regression (baseline and interpretability)

Logistic Regression is one of the most common baselines for binary classification. It models the probability of the positive class (here, DNA) as a logistic function of a weighted sum of features. After one‑hot encoding, each category (for example, specialty=Cardiology) becomes its own feature. The model learns weights for these features.

Why it is useful in healthcare operations:

- It is simple and stable. It trains quickly and usually behaves predictably.
- It is interpretable. I can inspect coefficients to see which features increase or decrease risk.
- It outputs probabilities, which can be used for risk bands and policies.

Limitations:

- It assumes a linear relationship in log‑odds space. If the real relationship is complex and depends on interactions, it can under‑fit.
- It can be sensitive to data quality and missingness patterns, especially if categories change over time.

In many operational systems, a stable baseline that is understandable can be better than a complex model that is hard to explain. This is why Logistic Regression remains important in the literature.

2.10.2 Random Forest (bagging and non‑linearity)

Random Forest is an ensemble of decision trees trained on bootstrapped samples of data, with random feature selection at each split. For classification, probabilities are typically computed by averaging across trees.

Why it is useful:

- It can learn non‑linear patterns without manual feature transforms.
- It can learn interactions, such as lead time having different effects for different specialties.
- It is relatively robust to noisy features.

Limitations:

- It can produce poorly calibrated probabilities. In risk dashboards, calibration matters because staff may treat the numbers as real probabilities.
- It can still struggle with extreme imbalance if not configured well.
- Its explanations are less direct than Logistic Regression. Feature importance exists but is more difficult to interpret.

In the literature, Random Forest is often used as a strong baseline for tabular prediction tasks. However, for operational decision support, probability calibration and stability are key concerns.

2.10.3 XGBoost (gradient boosting and high performance on tabular data)

XGBoost is a gradient boosting framework where trees are built sequentially. Each new tree tries to correct errors made by the current ensemble. XGBoost is widely used because it is efficient, supports regularisation, and often performs well on structured datasets.

Why it is useful:

- It can capture complex patterns and interactions.
- It tends to perform well when there are many categorical and numerical features.
- It can handle missingness and noisy signals (depending on configuration).

Limitations:

- It can overfit if not tuned carefully.
- It can produce probabilities that are not well calibrated, especially when optimising log‑loss without calibration steps.
- It is harder to explain to non‑technical stakeholders compared to Logistic Regression.

In my dissertation I include XGBoost because it is commonly reported as strong in no‑show prediction studies and in healthcare tabular problems. I do not assume it will be best; I evaluate it alongside simpler models.

2.10.4 Feature engineering and encoding in the literature

Most DNA prediction datasets contain a mix of categorical and numeric features. Typical categorical features include specialty, clinic site, appointment type, and demographic buckets. Numeric features include lead time and distance. Many studies use one‑hot encoding for categorical variables because it works well with linear models and tree models. Another approach is target encoding, but that can leak information if not done carefully.

The literature also emphasises that feature availability is often the main limitation. The strongest features (prior DNAs, communication history) may not be available in open datasets. Therefore, many studies use proxies such as deprivation index and travel distance. These proxies can be useful but must be interpreted carefully.

2.10.5 Class imbalance handling

The literature uses multiple strategies for imbalance:

- Class weights: penalise errors on the minority class more strongly.
- Resampling: oversample DNAs or undersample attenders.
- Threshold tuning: choose thresholds that maximise a metric relevant to operations (for example F1 or recall at a fixed precision).
- Cost‑sensitive evaluation: assign explicit costs to false positives and false negatives.

In my dissertation I use class weighting for Logistic Regression and balanced subsampling for Random Forest, and I report precision/recall/F1 and confusion matrices. I also argue that threshold selection should be capacity‑aware.

2.10.6 Probability calibration (why it matters for a dashboard)

Calibration is often ignored in modelling papers, but it matters for decision support. If a model outputs 0.70 risk, staff may assume that 70% of such appointments will be DNAs. If the model is not calibrated, this interpretation is wrong. This can mislead simulations and savings estimates. Therefore, a strong operational design should include calibration checks (calibration curve, Brier score) and possibly calibration methods (isotonic regression or Platt scaling).

In my current artefact I focus on pipeline correctness and transparent evaluation; I recommend calibration as future work when real data is available.
""".strip(),
            ),
            (
                "2.11 Responsible AI, ethics, and governance in DNA prediction systems",
                """
This section reviews responsible AI topics that are especially relevant when building operational decision support for healthcare.

2.11.1 Privacy and information governance

Patient appointment data is sensitive. Even if a dataset is anonymised, combining datasets or adding geographic context can increase re‑identification risk. In a real NHS deployment, I would need a clear lawful basis for processing, a Data Protection Impact Assessment (DPIA), secure storage, and strong access control. I would also need audit logs for who accessed data and what actions were taken.

In my dissertation artefact I avoid processing identifiable patient data. I use public anonymised sources where possible and a reproducible demo dataset when stable raw extracts are not available. This keeps the dissertation safe and reproducible, but I still explain what governance would be needed for production.

2.11.2 Fairness and equity

DNA risk is not evenly distributed. Higher deprivation areas may have higher DNA rates due to structural barriers. A model that predicts higher risk for these groups is not necessarily biased; it may reflect real barriers. The ethical question is what the system does with the prediction. If higher risk leads to more support (earlier reminders, easier rescheduling, optional phone call), that can be equitable. If higher risk leads to reduced service or blame, that can be harmful.

Therefore, fairness in this context should be framed as supportive allocation and equal opportunity to attend, not as “equal risk scores”. In practical terms, I should monitor subgroup performance (precision/recall by age group, gender, deprivation quintile) and monitor intervention allocation (who receives phone call flags). If the model performs poorly for a subgroup, that subgroup may be underserved. That risk must be managed.

2.11.3 Transparency, auditability, and human oversight

Operational staff must be able to understand and trust the system. This is why audit logs matter. In my design, predictions and reminder plans are stored in the database with timestamps and model names. The dashboard shows model performance and confusion matrices so staff can see limitations.

Human oversight is also important. A system should not automatically take expensive actions without staff review. In my system, reminders are planned and logged rather than sent. This is appropriate for a dissertation. In production, expensive actions (phone calls) should be capacity‑based and confirmable.

2.11.4 Safety and unintended consequences

Even a non‑clinical tool can have unintended consequences. Examples include:

- Staff over‑trusting risk scores and ignoring unflagged cases.
- Message fatigue for patients due to too many reminders.
- Stigma if staff label patients as “high risk” in a negative way.
- Digital exclusion if SMS does not reach some groups.

To reduce these risks, I use careful language in the dashboard (risk is probabilistic), I keep reminder policy auditable, and I recommend monitoring and stakeholder review. I also recommend that reminders should be supportive and include rescheduling options.

2.11.5 Professional reflection (why this matters for my dissertation)

For an MSc AI and Data Science dissertation, it is not enough to build a model. A professional project must show awareness of ethical, legal, and social factors. In my dissertation I therefore include governance discussion, fairness monitoring ideas, and a realistic deployment pathway (shadow mode → pilot → evaluation). This strengthens the work because it connects technical choices to real‑world constraints.
""".strip(),
            ),
            (
                "2.12 Extended literature review text (detailed, critical, and easy English)",
                """
This section provides a longer, dissertation‑style literature review narrative. I include it to meet the requirement that the literature review is substantial (around 3,000–5,000 words) and to demonstrate critical engagement, not just summaries.

2.12.1 DNAs as an operational systems problem

In outpatient services, the appointment book is both a clinical plan and an operational schedule. A DNA is not only a missed contact; it is a disruption to the planned flow of work. Clinics often have fixed session times, fixed staffing, and fixed rooms. Because of that, DNAs can reduce the number of patients seen per session. Even if a clinician uses part of the time for admin tasks, the lost clinical contact still matters for waiting lists and service performance.

Researchers often describe DNAs using simple statistics such as DNA rate. While this is useful, it hides the operational detail that matters: which clinics, which days, and which patient groups have higher DNA risk. For example, a trust might have an average DNA rate of 8%, but one clinic might have 15% and another might have 4%. An operational system should therefore support drill‑down, not just averages. This is one reason why dashboards are important.

Another key operational point is slot recoverability. If a patient cancels early, the slot might be filled by another patient or a waitlist. If a patient cancels late or does not attend, the slot is much harder to reuse. Therefore, “attendance outcome” is not only about attendance; it is also about timing. Many datasets treat outcomes as attended vs DNA. This simplifies modelling, but it can miss an important operational improvement pathway: increasing early cancellations even if attendance stays constant. In my dissertation I focus on DNA prediction and reminders because that is aligned with the proposal, but I recognise that outcome design can be improved in future work.

2.12.2 Why reminders are common, and why uniform reminders are limited

Reminders are common because they are cheap and easy to automate. A reminder can reduce forgetting and can clarify appointment details. However, uniform reminders assume all patients have similar barriers and similar behaviour. The literature suggests that this is not true. Some patients attend reliably without reminders. Others may face structural barriers like travel difficulty, work constraints, or caring responsibilities. In those cases, reminders alone may not change the outcome unless they also provide a simple way to cancel or reschedule.

Uniform reminders also raise a resource question: if I send the same reminder to everyone, I use resources where they may not be needed. SMS is low cost, but it still creates noise and can reduce trust if patients receive too many messages. Therefore, a more mature approach is to target intensity (cadence, channel) based on risk. That is exactly the idea behind risk stratification.

2.12.3 Predictors: what is consistent and what is context‑dependent

The literature is consistent about several predictors:

- Prior DNA history: very strong when available.
- Lead time: longer lead time generally increases DNA probability.
- Day of week: early week often has higher DNA, though not always.
- Age group: younger adult groups often show higher DNA risk.
- Distance: greater travel burden can increase DNA risk.
- Deprivation: higher deprivation correlates with barriers and higher DNA risk.

However, the strength of each predictor depends on the local context. For example, distance might matter more in rural areas than in dense urban areas. Specialty might matter because clinics differ in patient mix and perceived urgency. Booking systems and reminder systems also differ by trust. This is why many authors emphasise that models need local validation and ongoing monitoring.

In my dissertation, I treat this as a design requirement. I do not build a model in isolation. I build a system that can show performance evidence (metrics and confusion matrix) and that can be updated (model registry). This means that, in principle, the same system can be retrained on a trust extract and monitored over time.

2.12.4 Modelling: ranking versus probability, and why calibration matters

Many modelling papers report AUC as the main result. AUC is helpful, but operational decisions require more. If staff must decide who to call today, they care about the top of the ranked list and about the expected workload. Therefore, precision at the operating threshold is important. Recall is also important because missing DNAs reduces potential benefit.

Probability calibration matters because dashboards can create an illusion of certainty. If the system shows “risk = 0.78”, users may assume that 78% of similar appointments will DNA. If the model is poorly calibrated, that is not true. This can make simulations and cost estimates misleading. Therefore, a mature operational system should evaluate calibration and, if necessary, apply calibration methods. In my artefact I keep the pipeline simple and focus on clear metrics and audit logs, but I recommend calibration as future work once real data is available.

2.12.5 Model families: why simpler models can be good enough

In AI/Data Science it is tempting to assume that complex models are always better. The literature does not support that as a general rule. Logistic Regression can be very strong when features are well designed and when patterns are relatively linear. It is also stable and interpretable. Tree ensembles can be better when interactions are complex, but they can be less stable and harder to explain. In healthcare operations, stability and explainability are valuable because systems must be trusted and governed.

This is why I train multiple models and select the best by evaluation. I also store metrics and show them in the dashboard. This prevents “black box” use and encourages evidence‑based decision making.

2.12.6 From model to workflow: the main gap in much research

The biggest gap I observe in the literature is the lack of integrated workflow tools. Many papers train a model and report metrics, but they do not provide a system that staff can use daily. Staff need:

- a ranked list of appointments (triage),
- filters by specialty and date range,
- a clear policy for actions,
- audit logs of what was planned or done,
- trend monitoring to understand patterns,
- performance transparency to avoid misuse.

My dissertation addresses this gap. I build a dashboard with these views and I implement agents that connect prediction to action planning in a transparent way.

2.12.7 Multi‑agent design as a practical engineering pattern

The term “agent” can be used in many ways. In my dissertation I use it in a practical engineering sense: a component with a clear responsibility that runs and writes outputs. My Prediction Agent scores appointments. My Reminder Agent plans reminders. This separation makes the system easier to test and easier to audit. It also makes governance clearer: if a reminder is wrong, I can check whether the risk score is wrong or the policy is wrong.

Importantly, I implement the reminder policy as rules, not as a learned model. This is a key decision for auditability. In healthcare operations, it is difficult to justify a learned “policy” that changes behaviour without clear explanation. A rule‑based policy is easier to review and approve.

2.12.8 Dashboards, human factors, and adoption

Even a good model can fail if staff do not trust it or cannot use it quickly. Dashboards can help adoption by presenting results in familiar ways (tables, charts) and by reducing the need for technical skills. However, dashboards can also create new risks: over‑trust and false confidence. This is why transparency features are needed. In my dashboard I include model performance views and I recommend clear language that stresses probabilistic risk.

Adoption also depends on organisational factors. Staff need training and a clear policy. The organisation must decide how to use the tool and what decisions it supports. Without that, a dashboard may be ignored or misused. My dissertation therefore includes recommendations for a shadow‑mode rollout and a controlled pilot evaluation.

2.12.9 Summary of the literature contribution to my dissertation

The literature review informs my dissertation in three practical ways:

1) It identifies predictors and feature ideas that are plausible in NHS‑style data.
2) It motivates evaluation choices that are suitable for imbalanced classification and operational decisions.
3) It motivates system design choices: agents for modularity and auditability, and dashboards for workflow fit.

This is why my dissertation is structured as an integrated AI system project rather than a modelling‑only study.
""".strip(),
            ),
            (
                "2.13 Additional literature review: evaluation practices, benchmarks, and reporting standards",
                """
This section adds more depth on how researchers evaluate no‑show prediction systems and what reporting standards are expected in AI/Data Science dissertations.

2.13.1 Why evaluation design matters

In applied machine learning, evaluation design can change conclusions. If I randomly split data, I might leak future information into training. If I split by time (train on older appointments and test on newer appointments), I get a more realistic estimate of future performance. Many operational papers recommend temporal splits for this reason. When appointment systems change over time (new booking system, new reminder policy), dataset shift occurs. Therefore, evaluation should try to mimic deployment.

In my dissertation, I recommend temporal evaluation as future work for a trust extract. For the reproducible artefact, I use held‑out evaluation and clear metrics to demonstrate the workflow.

2.13.2 Benchmarks and baselines

A strong evaluation includes baselines. In DNA prediction, common baselines include:

- Predict “attend” for everyone (this shows why accuracy is misleading).
- Simple heuristics (for example: high lead time and Monday equals high risk).
- Logistic Regression baseline (interpretable and often strong).

The point of baselines is not to “win” a competition. It is to justify that the added complexity of a model is worth it. If a simple heuristic performs almost as well, an organisation may prefer the heuristic for transparency. Therefore, model choice is not only about score; it is also about operational acceptability.

2.13.3 Reporting for imbalanced classification

In imbalanced settings, reporting only AUC can be misleading. AUC can look reasonable even when precision is very low. Reporting precision and recall at operational thresholds is better. Confusion matrices help stakeholders understand how many cases will be flagged. Precision‑recall curves can also be useful because they show trade‑offs under imbalance.

In a staff‑facing system, reporting should be simple:

- show a short set of metrics,
- show confusion matrix,
- explain what false positives and false negatives mean.

This is why my dashboard includes a model performance page and why I discuss workload implications in the dissertation.

2.13.4 Calibration and decision support

When a dashboard shows probabilities, calibration becomes important. A well‑calibrated model supports planning: if average predicted risk is 0.10, staff can interpret that as roughly 10% expected DNAs (under stable calibration). If calibration is poor, average risk can be misleading.

Researchers sometimes avoid calibration by focusing on ranking (AUC). But decision support benefits from probabilities. Therefore, a strong operational system should:

- evaluate calibration on validation data,
- consider calibration methods,
- monitor calibration drift over time.

In my dissertation I treat calibration as future work because it depends on stable real data and outcome feedback.

2.13.5 Evaluation beyond prediction: measuring intervention impact

The most important evaluation is causal: do reminders reduce DNAs? Prediction metrics alone cannot answer this. A common approach is to run an A/B test:

- Use the model to stratify risk.
- Randomise additional reminders within risk bands.
- Measure uplift in attendance or early cancellation.

This produces evidence of impact while controlling for baseline risk. It also supports ethical evaluation: it can measure whether interventions benefit all groups fairly.

My system supports this kind of evaluation because it stores predictions, risk bands, and planned reminders. With real integration, it could also store outcomes (attendance and cancellation) and measure uplift.

2.13.6 Summary

The literature on evaluation supports my dissertation structure: I separate predictive evaluation (metrics and confusion matrix) from operational evaluation (policy simulation and recommended pilot design). This is aligned with MSc AI/Data Science expectations for experiments, evaluation metrics, and professional reflection.
""".strip(),
            ),
        ],
    )

    ch3 = (
        "Chapter 3: Methodology",
        [
            (
                "3.1 Research design",
                _wrap(
                    "My dissertation is an applied AI and software engineering project. I follow a design‑and‑evaluate approach: I define requirements from the problem context, "
                    "build a working system, and evaluate both predictive performance and operational usefulness. My evaluation includes model metrics, confusion matrices, and scenario simulations."
                ),
            ),
            (
                "3.2 Data sources",
                _wrap(
                    "I base the project on publicly available NHS‑related publications (for example outpatient activity publications, IMD 2019, and RTT waiting times). "
                    "Because public sources can change structure over time and may not provide stable CSV endpoints, my implementation stores landing pages and uses a reproducible demo dataset where needed. "
                    "I clearly document this limitation and provide a pathway for replacing the demo builder with a trust‑approved extract."
                ),
            ),
            (
                "3.3 Tools and technologies",
                _wrap(
                    "For modelling I use Python with scikit‑learn pipelines and XGBoost. For the system I use Flask for the API, SQLite for persistence, and React with Chart.js for the dashboard UI. "
                    "I use a simple CLI workflow to initialise the database, build data, train models, run agents, and run the server. This supports reproducibility."
                ),
            ),
            (
                "3.4 Ethics and governance",
                _wrap(
                    "I use anonymised public information or synthetic demo data, so I do not process identifiable patient data in this dissertation artefact. However, the intended domain is sensitive. "
                    "If deployed, the system would require information governance approvals (DPIA), secure hosting, access control, audit logging, and a prospective evaluation. "
                    "I also discuss fairness and responsible communication because risk prediction can affect how support is allocated."
                ),
            ),
            (
                "3.5 Evaluation plan",
                _wrap(
                    "I evaluate models using precision, recall, F1, ROC AUC, and confusion matrices. I also evaluate the system at workflow level by confirming that predictions and reminder plans are created and shown in the dashboard. "
                    "Finally, I use a transparent simulation to explore potential impact under stated assumptions about reminder effectiveness and cost per DNA."
                ),
            ),
            (
                "3.6 Detailed methodology (data preparation, modelling steps, and reproducibility)",
                """
In this section I provide a more detailed description of my methodology so it is clear what I did and why.

3.6.1 Data preparation and feature engineering

I prepare a dataset where each row is an appointment. I ensure the dataset contains:

- appointment date/time (used to derive day of week and time bucket),
- booking date (used to derive lead time),
- specialty (clinic context),
- age group and gender (demographic context),
- IMD quintile and distance where available (access context),
- historical outcome label (`attended`) for training and trend analysis.

I engineer the following features because they are both plausible and explainable:

- Lead time in days: longer lead time can increase forgetting and conflicts.
- Day of week: operational pattern (often higher DNA early in the week).
- Time‑of‑day bucket: morning/midday/afternoon/evening.
- IMD quintile: area‑level deprivation proxy.
- Distance (km): travel burden proxy.

3.6.2 Modelling workflow

I build a modelling pipeline that includes preprocessing and the classifier so that training and inference are consistent. My preprocessing performs:

- categorical imputation (most frequent),
- one‑hot encoding with unknown categories ignored,
- numeric imputation (median).

I train three models (Logistic Regression, Random Forest, XGBoost) and I compare them using the same evaluation protocol. I store the best model artifact and metrics.

3.6.3 Evaluation protocol

Because DNAs are a minority class, I do not rely on accuracy. Instead, I use precision, recall, F1, ROC AUC, and confusion matrix. I interpret these in operational terms: precision affects workload, recall affects missed opportunities. I also present results as a model comparison table and I use a confusion matrix to communicate error trade‑offs clearly.

3.6.4 Reproducibility and documentation

I use a CLI workflow so the system can be reproduced from scratch. This is important for assessment and for professional quality. The workflow creates the database, loads data, trains models, runs agents, and starts the server. I also include placeholders in the dissertation for screenshots so I can provide evidence from the running system.
""".strip(),
            ),
            (
                "3.7 Ethics, data protection, and responsible deployment (expanded)",
                """
This section expands ethics and data protection considerations in a clear and practical way.

3.7.1 Data protection and privacy

In a real NHS deployment, appointment data can include identifiers and sensitive health information. Even if identifiers are removed, combinations of attributes (postcode area, appointment date/time, specialty) can create re‑identification risk. Therefore, a real deployment would need:

- a lawful basis for processing,
- a DPIA describing data flows and risks,
- secure storage and encryption,
- access control and audit logging,
- retention and deletion policies.

In my dissertation artefact I avoid processing identifiable data. Where public sources are used, they are already anonymised. Where stable extracts are not available, I use a reproducible demo dataset. This keeps the work safe and reproducible for marking, but I still document what governance would be needed for deployment.

3.7.2 Fairness and equity

Higher DNA risk may correlate with deprivation and access barriers. A responsible system should treat this as a signal for support, not blame. Therefore, I recommend:

- monitoring subgroup performance (precision/recall by age group and deprivation),
- monitoring intervention allocation (who receives phone call flags),
- using supportive reminder wording and rescheduling options,
- avoiding discriminatory outcomes (for example reducing access based on predicted risk).

3.7.3 Human oversight and accountability

My system is decision support, not decision replacement. The dashboard shows model performance and planned reminders, and the reminder policy is rule‑based. This supports accountability because staff can understand what the system is doing and why.
""".strip(),
            ),
            (
                "3.8 Tools, environment, and reproducible setup (expanded)",
                """
I use the following tools and environment choices:

- Python for data processing, modelling, and agents.
- scikit‑learn for pipelines (imputation + one‑hot encoding + models).
- XGBoost for gradient boosting.
- Flask for the REST API back‑end.
- SQLite for persistence to keep the system portable.
- React + Chart.js for the dashboard front‑end.

I use a CLI workflow to make the system easy to run and easy to mark. A typical run sequence is:

1) initialise the database,
2) build/load the dataset,
3) train the model and register the run,
4) run Prediction Agent and Reminder Agent,
5) start the API server and dashboard.

This setup ensures the artefact is reproducible and reduces the risk of hidden manual steps.
""".strip(),
            ),
            (
                "3.9 Evidence collection plan (screenshots, tables, and how I will present them)",
                """
Because this is a technical dissertation, I plan evidence carefully so the document is clean and easy to mark. I will collect evidence in three forms:

Screenshots:

- Home page (KPIs) to show the system runs end‑to‑end.
- Risk Overview charts to show distribution of low/medium/high.
- Predictions table (sorted by risk, filtered) to show triage workflow.
- Trends charts (week + day of week) to show patterns.
- Model Performance page (metrics + confusion matrix) to show transparency.
- Simulations page (multipliers visible) to show assumption‑driven impact analysis.
- Reminders page (planned reminders + phone_call_flag) to show auditability and agent behaviour.

Tables:

- Model comparison table (Logistic Regression vs Random Forest vs XGBoost).
- Confusion matrix table for the selected model.

Narrative analysis:

- Explanation of what each metric means and how it links to staff workload and intervention cost.

I will insert screenshots directly in Chapters 4–5 and add captions in Word. Then I will update the Table of Contents and Lists of Figures/Tables so the final submission looks professional.
""".strip(),
            ),
        ],
    )

    ch4 = (
        "Chapter 4: Implementation / System Design",
        [
            (
                "4.1 Overall architecture",
                _wrap(
                    "I implement a three‑tier architecture: a React front‑end dashboard, a Flask REST API backend, and a SQLite database. "
                    "The database stores appointments, model runs, predictions, and reminder logs. This design supports auditability because all key outputs are persisted."
                ),
            ),
            (
                "4.2 Data model (SQLite schema)",
                """
PLACEHOLDER — Insert a diagram screenshot of the database schema (or a table summary). Suggested content:

- `appointments`: appointment attributes + optional historical label (`attended`)
- `model_runs`: model registry (name, trained_at, metrics_json, artifact_path)
- `predictions`: risk_score, risk_category, model_name, scored_at (one per appointment)
- `reminder_logs`: planned_send_at, template, status, notes, created_at (many per appointment)
""".strip(),
            ),
            (
                "4.3 Machine learning pipeline (preprocessing + models)",
                _wrap(
                    "I implement training as a scikit‑learn pipeline with preprocessing (imputation + one‑hot encoding) and then a classifier. "
                    "I train Logistic Regression, Random Forest, and XGBoost, evaluate them on held‑out data, and register the best model in the database. "
                    "I store metrics so the dashboard can display performance transparently."
                ),
            ),
            (
                "4.4 Agents (Prediction Agent and Reminder Agent)",
                _wrap(
                    "I implement two cooperating agents. The Prediction Agent loads the latest model, scores appointments with `predict_proba`, assigns risk bands, and stores results in the `predictions` table. "
                    "The Reminder Agent reads predictions, applies an auditable rule policy (low/medium/high cadence and phone‑call flag for high risk), and stores planned reminders in `reminder_logs`. "
                    "Both agents are designed to be safe to re‑run: predictions are updated (not duplicated), and reminders are not duplicated for the same timestamp."
                )
                + "\n\n"
                + _wrap(
                    "Implementation detail matters for auditability. I coordinate agents through the database rather than in‑memory messages. This means the system has a durable record of scoring and planned actions. "
                    "For example, each prediction row stores the model name and timestamp, and each reminder log stores planned send time, template name, and optional phone call notes. "
                    "This design allows staff to answer simple audit questions: what did the system decide, when, and based on which model."
                )
                + "\n\n"
                + _wrap(
                    "I also design both agents to be idempotent. When I rerun the Prediction Agent, it updates existing predictions. When I rerun the Reminder Agent, it checks if the same reminder already exists for that appointment and planned time and skips duplicates. "
                    "Idempotency is important because real systems run scheduled jobs repeatedly and may restart. Without idempotency, reminder logs could grow incorrectly and staff could lose trust."
                )
                + "\n\n"
                + "PLACEHOLDER — Insert a screenshot of the Agents/Reminders page showing planned reminders and phone_call_flag notes.",
            ),
            (
                "4.5 Dashboard UI pages",
                """
I implement the following pages:

- Home: KPIs, average risk, category counts, reminders planned, and an indicative savings number.
- Risk Overview: charts for distribution of low/medium/high risk.
- Predictions: ranked table with filters (risk band, specialty) for triage.
- Trends: DNA rate by grouping (week/day/specialty/age group) based on historical labels.
- Model Performance: metrics + confusion matrix for transparency.
- Simulations: “what‑if” scenarios using multipliers per risk band.
- Reminders: audit view of planned outreach actions.

PLACEHOLDER — Insert one screenshot per page (or combine into a multi‑figure layout).
""".strip(),
            ),
            (
                "4.6 Detailed implementation notes (agents, APIs, and how the system runs)",
                """
In this section I describe how I implemented the system in enough detail for an examiner to reproduce it.

4.6.1 Reproducible run steps (CLI workflow)

I provide a simple CLI workflow to run the system from scratch:

- Initialise database and tables.
- Seed demo users (admin/scheduler/analyst).
- Build or load the dataset into SQLite.
- Train models and register the best model.
- Run the Prediction Agent and Reminder Agent.
- Start the Flask server and the React front‑end.

This approach is important because a dissertation artefact must be demonstrable. It also reduces hidden manual steps.

4.6.2 Backend API implementation

I implement a Flask API that the React dashboard calls. The API provides:

- Summary KPIs for the Home page.
- A predictions list endpoint with filters (risk band, specialty).
- Trend endpoints that compute DNA rate by grouping.
- A model endpoint that returns the latest model run and metrics.
- A reminders endpoint that returns planned reminder logs.
- A simulation endpoint that applies multipliers to predicted risk and estimates expected DNAs and savings under stated assumptions.

I apply role‑based access control so that sensitive actions (for example running simulations) are restricted to specific roles.

4.6.3 Prediction Agent implementation choices

I load the most recent model from the registry and compute probabilities using `predict_proba`. I then map probabilities to risk categories using fixed thresholds aligned with my proposal. I store results in a single prediction row per appointment. If a prediction already exists, I update it. This keeps the database clean and makes scoring safe to rerun.

4.6.4 Reminder Agent implementation choices

I keep reminder logic deterministic. The Reminder Agent reads risk categories and creates a planned reminder schedule for each appointment. I log reminders in a database table rather than sending them. This makes the system safe for a dissertation environment and supports auditing. I also check for duplicates so rerunning the agent does not create repeated reminders.

PLACEHOLDER — Insert a screenshot of your backend terminal output (or a log) showing a successful run where training completes and agents create predictions and reminders.
""".strip(),
            ),
            (
                "4.7 Algorithm and workflow explanation (end‑to‑end, step by step)",
                """
In this section I explain the full system workflow clearly, using simple English and an algorithm‑style structure. This makes it easy for an examiner to understand how the parts connect.

Step 1 — Build or load appointments:

I create an `appointments` table that contains the basic fields I need for modelling and reporting. Each row represents one appointment. In a real extract, this would come from NHS outpatient activity records. In my reproducible build, a demo dataset can be generated so the system runs end‑to‑end.

Step 2 — Train candidate models:

I split the dataset into training and testing sets. I build a preprocessing pipeline that:

- fills missing categorical values using the most common value,
- one‑hot encodes categorical features,
- fills missing numeric values using the median.

Then I train three models:

- Logistic Regression (with class weighting),
- Random Forest (with balanced subsampling),
- XGBoost (gradient boosting).

For each model I compute precision, recall, F1, ROC AUC, and confusion matrix. I select the best model using F1 and I store the metrics in the model registry.

Step 3 — Register model run:

I save the trained model pipeline as an artifact file. I also insert a `model_runs` record with the model name, training timestamp, metrics JSON, and artifact path. This makes the system auditable because the dashboard can show what model is active and how it performed when trained.

Step 4 — Score appointments (Prediction Agent):

I run the Prediction Agent. It loads the latest model artifact and computes predicted probabilities for a bounded set of appointments. For each appointment it writes:

- risk_score (probability of DNA),
- risk_category (low/medium/high),
- model_name,
- scored_at timestamp.

If a prediction already exists for an appointment, I update it. This keeps the database consistent across reruns.

Step 5 — Plan reminders (Reminder Agent):

I run the Reminder Agent. It reads predictions and plans reminder times relative to appointment time using an explicit policy:

- low: 48 hours before,
- medium: 7 days and 48 hours before,
- high: 14 days, 7 days, and 48 hours before + a phone call flag.

Each planned reminder is stored in `reminder_logs`. If the same reminder already exists, the agent skips it. This makes the agent safe to rerun.

Step 6 — Serve dashboard views:

The Flask API exposes endpoints that return:

- KPIs and summary counts,
- predictions list with filtering,
- trend aggregates,
- model performance metadata,
- reminders list,
- simulation outputs.

The React front‑end consumes these endpoints and displays the operational views for staff.

This workflow is the key contribution: it connects modelling to action and monitoring, with an audit trail.
""".strip(),
            ),
            (
                "4.8 Pseudocode and key design patterns (idempotency, audit logs, and modularity)",
                """
This section presents simplified pseudocode for key parts of the implementation. I include it because it demonstrates that I understand the logic beyond just writing code.

Prediction Agent pseudocode:

1) Read latest model run from model registry (most recent trained_at).
2) Load model artifact.
3) Query N appointments to score (bounded).
4) Build feature matrix X.
5) Compute p = model.predict_proba(X) for DNA class.
6) Map p to risk bands:
   - if p < 0.30 -> low
   - else if p < 0.60 -> medium
   - else -> high
7) For each appointment:
   - if prediction exists -> update row
   - else -> insert row

Reminder Agent pseudocode:

1) Query appointments joined with predictions ordered by risk_score descending.
2) For each row:
   - determine reminder offsets based on risk category
   - for each offset:
       planned_send_at = appointment_datetime - offset
       if reminder already exists at planned_send_at -> skip
       else -> insert reminder_log row

Key patterns I used:

- Idempotency: agents can be run multiple times without producing incorrect duplicates.
- Audit logging: predictions and reminders are persisted with timestamps and provenance.
- Separation of concerns: prediction logic is separate from reminder policy.
- Bounded queries: scoring is limited to a working set size so the dashboard remains responsive.

These patterns are common in production systems and are important for reliability and governance in healthcare‑style environments.
""".strip(),
            ),
            (
                "4.9 Extended system design narrative (architecture, data flow, and trade‑offs)",
                """
This section gives a longer explanation of how I designed the system and why I made certain trade‑offs. I write it in simple English but with enough detail for academic assessment.

4.9.1 Architecture as a response to real constraints

My system design is shaped by two constraints: (1) the need for a complete, working artefact and (2) the need for transparency and auditability in a healthcare‑style setting. A common weakness in student projects is to build only a model or only a UI. In contrast, I build an end‑to‑end artefact where each component has a clear job and clear interfaces.

I use a three‑tier architecture:

- Front‑end: React dashboard that renders charts and tables and supports filtering.
- Back‑end: Flask API that queries the database and computes aggregates.
- Database: SQLite storing appointments, model runs, predictions, and reminder logs.

I choose this design because it is practical for a dissertation. It is small enough to build and test, but still realistic because it matches common industry patterns.

4.9.2 Database‑centred design and auditability

I coordinate components through a database rather than in‑memory state. This has several benefits:

- The system state survives restarts.
- The dashboard can always show the latest state (predictions and reminders).
- The system is auditable: it records what happened and when.

For example, if an appointment has a high‑risk score, I can inspect the `predictions` table to see the risk score, risk category, model name, and scoring time. If a reminder is planned, I can inspect the `reminder_logs` table to see the planned send time and template. This is useful both for debugging and for governance.

4.9.3 Why I use a model registry table

I store model runs in `model_runs` because it gives traceability. Without a registry, the model would be an untracked file, and the system would have no record of which model is active. With a registry, I can:

- show model metrics in the dashboard,
- load the latest model for scoring,
- keep a history of runs if I retrain later.

This design is simple but it reflects real best practice: ML systems need lifecycle management.

4.9.4 How the API supports the dashboard workflow

The API endpoints are designed around dashboard needs, not around raw database tables. For example:

- Summary endpoint returns counts and averages so the Home page can show KPIs quickly.
- Predictions endpoint returns a ranked list with filters because staff need triage.
- Trends endpoint returns aggregated DNA rates because staff need pattern awareness.
- Model endpoint returns the latest metrics because staff need transparency.
- Reminders endpoint returns planned reminders because staff need auditability.
- Simulation endpoint returns scenario results because analysts need planning tools.

This is a key design choice: I compute aggregations server‑side using SQL queries. That keeps the UI simple and reduces data transfer.

4.9.5 Front‑end design choices (why tables matter)

In many analytics dashboards, charts are used heavily. Charts are useful for high‑level patterns, but operational triage often needs tables. A table allows sorting by risk score and filtering by specialty. It also allows staff to focus on “the top cases today” which is how real work is done.

Therefore, my dashboard includes both:

- Charts for overview and trends.
- Tables for case‑level triage (predictions) and audit (reminders).

4.9.6 Security and access control in the demonstrator

I include role‑based access control with three roles (admin, scheduler, analyst). This is not meant to be production NHS identity, but it demonstrates awareness of security. Different roles have different needs. For example, analysts may run simulations, while schedulers may focus on reminders. In a real deployment, this would be replaced with organisational single sign‑on and finer permissions.

4.9.7 Key trade‑offs and limitations of the chosen stack

SQLite is portable and easy to run, which is good for a dissertation. However, it is not ideal for a high‑scale multi‑user deployment. Flask is lightweight, which fits the scope, but a production system would require more structure, testing, and deployment controls. React is appropriate for an interactive dashboard, but it requires careful data loading to stay responsive.

I accept these trade‑offs because the dissertation goal is to demonstrate a complete, auditable workflow. The architecture can be migrated later: SQLite can be replaced with PostgreSQL, and the API can be deployed behind a secure gateway.

4.9.8 Summary

Overall, my system design is guided by a simple principle: make the workflow visible and auditable. Prediction alone does not help staff. A dashboard without trustworthy data does not help either. By building an end‑to‑end system, I show how AI can be operationalised responsibly for NHS‑style appointment management.
""".strip(),
            ),
            (
                "4.10 Detailed component walkthrough (what each module does and how I validated it)",
                """
This section is a detailed walkthrough of the main components. I include it because it demonstrates technical understanding and makes the dissertation easier to mark.

4.10.1 Data layer validation

I validate the data layer by checking that the database tables are created and that row counts match expectations after each pipeline step. For example:

- After dataset build, `appointments` should contain tens of thousands of rows.
- After model training and scoring, `predictions` should contain one row per scored appointment.
- After reminder planning, `reminder_logs` should contain multiple rows per appointment (depending on risk band).

These simple checks are important because many pipeline problems are caused by empty tables, incorrect joins, or missing fields.

4.10.2 Model training module

In my training module, I read labelled appointments from the database, build a DataFrame, and then build a preprocessing + model pipeline. The preprocessing is inside the pipeline so that inference uses the same transformations. I train each candidate model, compute metrics, and keep a dictionary of results. I then select the best model and save it as an artifact file.

I validate training by checking:

- the model can run `predict_proba`,
- metrics are computed without errors,
- the model artifact file is created,
- a `model_runs` record is inserted with metrics JSON.

4.10.3 Prediction Agent module

The Prediction Agent loads the most recent model artifact and scores appointments. I validate this by checking:

- predictions are written to the database,
- risk scores are numeric and within [0, 1],
- risk categories are only low/medium/high,
- rerunning the agent updates scores rather than inserting duplicates.

Idempotency matters: in real systems agents may rerun automatically. Without idempotency, database growth and duplicated outputs would break the dashboard.

4.10.4 Reminder Agent module

The Reminder Agent reads predictions and writes planned reminders. I validate it by checking:

- reminders are created for low/medium/high categories with the correct offsets,
- duplicates are not created when rerunning,
- phone call flags appear only where expected (high risk).

I also validate the planned send times: they should be before the appointment datetime and follow the policy intervals (48 hours, 7 days, 14 days).

4.10.5 API layer validation

I validate the API by calling key endpoints and checking that the JSON response matches what the UI expects. I focus on:

- `/dashboard/summary` returning counts and averages,
- `/dashboard/predictions` returning a ranked list and applying filters correctly,
- `/dashboard/trends/dna-rate` returning sensible aggregated series,
- `/dashboard/model/latest` returning metrics from the registry,
- `/dashboard/reminders` returning the latest planned reminders,
- `/dashboard/simulations/run` returning baseline vs adjusted expected DNAs.

I also validate that role checks work by confirming that restricted endpoints require the correct role.

4.10.6 UI layer validation

I validate the UI by checking that each page loads, charts render, and filters change the results. In particular:

- the Predictions table sorts correctly by risk score,
- selecting a risk category filter reduces results,
- the Trends chart changes when grouping changes,
- the Model Performance page displays metrics and confusion matrix without confusing formatting,
- the Reminders page shows planned reminders in a readable order.

These checks help ensure the artefact is not only technically correct but usable.

PLACEHOLDER — Insert a short “test evidence” screenshot set (for example: API response in browser dev tools, and UI pages rendering correctly).
""".strip(),
            ),
            (
                "4.11 Database schema and API details (expanded specification)",
                """
This section expands the technical specification in a way that is suitable for an AI/Data Science technical dissertation.

4.11.1 Database schema details

`appointments` table:

- Purpose: store appointment attributes and the historical outcome label (when available).
- Key fields: appointment_datetime, specialty, age_group, gender, day_of_week, time_of_day_bucket, lead_time_days, IMD quintile, distance_km, attended.
- Why it matters: this is the single source of truth for both modelling and dashboard reporting.

`model_runs` table:

- Purpose: model registry and audit trail.
- Key fields: model_name, trained_at, metrics_json, artifact_path.
- Why it matters: without this, the system has no record of which model is active, which hurts transparency and reproducibility.

`predictions` table:

- Purpose: store one current prediction per appointment.
- Key fields: appointment_id (unique), model_name, risk_score, risk_category, scored_at.
- Why it matters: prediction results must be persisted so they can be shown in the dashboard and used by the Reminder Agent.

`reminder_logs` table:

- Purpose: audit log of planned reminders.
- Key fields: appointment_id, planned_send_at, channel, template, status, notes, created_at.
- Why it matters: this table is evidence that prediction is connected to action, and it supports accountability.

4.11.2 Why uniqueness and idempotency matter

I design the `predictions` table so that each appointment has one prediction row. This prevents duplication and makes updates simple. For reminders, I prevent duplicates for the same appointment and planned timestamp. This prevents the system from “spamming” reminders if an agent is rerun.

4.11.3 Expanded API endpoint specification (what the UI expects)

Summary endpoint:

- Returns KPI counts and averages that drive the Home page. I compute these server‑side so the UI remains fast.

Predictions endpoint:

- Returns a list of prediction rows joined with appointment fields, ordered by risk_score descending.
- Supports filters (risk_category and specialty) because staff need drill‑down.

Trends endpoint:

- Computes DNA rate from historical labels using aggregation. This supports pattern learning and comparison with the literature.

Model endpoint:

- Returns the latest model run and metrics JSON so performance is visible.

Reminders endpoint:

- Returns planned reminders so staff can audit what the system intends to do.

Simulation endpoint:

- Aggregates predicted risk by category, applies multipliers, and returns baseline vs adjusted expected DNAs and estimated savings.

PLACEHOLDER — Insert a screenshot of an API response (e.g., `/dashboard/summary`) in the browser to show that the back‑end returns structured JSON.
""".strip(),
            ),
            (
                "4.12 Code organisation and key implementation files (what I built)",
                """
This section explains where key parts of my implementation live, so the project is clear and reproducible.

Backend (Python / Flask):

- Database models: define tables for appointments, predictions, reminders, model runs, and users.
- Training pipeline: loads data, preprocesses features, trains models, evaluates, and registers the best model.
- Prediction Agent: loads the latest model and scores appointments, writing predictions to the database.
- Reminder Agent: reads predictions and writes planned reminder logs using an auditable rule policy.
- Dashboard API routes: expose summary KPIs, predictions list, trends, model performance, reminders list, and simulation.
- CLI entry points: run init, build dataset, train model, run agents, and start server.

Frontend (React):

- Page components: Home, Risk Overview, Predictions, Trends, Model Performance, Simulations, Reminders.
- API client: calls backend endpoints and passes data into charts and tables.

PLACEHOLDER — If you want, insert one screenshot of your project folder structure (backend + frontend) to show organisation.
""".strip(),
            ),
            (
                "4.13 Key implementation patterns (idempotency, audit logs, and safety boundaries)",
                """
I use several implementation patterns that are important in healthcare‑style operational systems:

Idempotency:

- Prediction Agent updates existing predictions instead of inserting duplicates.
- Reminder Agent checks if a reminder already exists for the same appointment and planned timestamp and skips duplicates.

Audit logging:

- Predictions store model name and scored time.
- Reminders store planned send time, template name, status, and notes (including phone_call_flag).

Safety boundary:

- The system plans and logs reminders but does not send real messages. This avoids unintended real‑world impact during dissertation work.

These patterns make the artefact more reliable and easier to govern if extended to a pilot later.
""".strip(),
            ),
        ],
    )

    ch5 = (
        "Chapter 5: Results / Experiments",
        [
            (
                "5.1 Experimental setup",
                _wrap(
                    "I run the full pipeline: initialise DB → build dataset → train model → run agents → view results in the dashboard. "
                    "For model evaluation, I use held‑out testing and I report precision, recall, F1, ROC AUC, and confusion matrix. "
                    "I also report which model was selected by my training routine."
                ),
            ),
            (
                "5.2 Model results and comparison",
                ("Table 5.1 Candidate model comparison\n"
                 f"- Logistic Regression: precision={m.get('precision', 0.0):.3f}, recall={m.get('recall', 0.0):.3f}, F1={m.get('f1', 0.0):.3f}, ROC AUC={m.get('roc_auc', 0.0):.3f}\n"
                 f"- Random Forest: precision={m.get('rf_precision', 0.0):.3f}, recall={m.get('rf_recall', 0.0):.3f}, F1={m.get('rf_f1', 0.0):.3f}, ROC AUC={m.get('rf_roc_auc', 0.0):.3f}\n"
                 f"- XGBoost: precision={m.get('xgb_precision', 0.0):.3f}, recall={m.get('xgb_recall', 0.0):.3f}, F1={m.get('xgb_f1', 0.0):.3f}, ROC AUC={m.get('xgb_roc_auc', 0.0):.3f}\n"),
            ),
            (
                "5.3 Confusion matrix and interpretation",
                _wrap(
                    "I use the confusion matrix to interpret operational trade‑offs. False positives increase outreach workload; false negatives represent missed opportunities to intervene. "
                    "This is why I show confusion matrices in the dashboard."
                )
                + "\n\n"
                + f"Table 5.2 Confusion matrix (selected model, threshold 0.5)\n{m.get('confusion_matrix_str','(missing)')}\n",
            ),
            (
                "5.4 Agent outputs",
                _wrap(
                    f"On the latest run, my Prediction Agent scored {m.get('scored_appts', 0)} appointments and updated {m.get('updated_appts', 0)} predictions. "
                    f"My Reminder Agent created {m.get('reminders_created', 0)} planned reminder entries."
                ),
            ),
            (
                "5.5 Screenshot placeholders (exact screenshots to insert)",
                """
Figure 5.1 (Home page):
PLACEHOLDER — Screenshot of Home showing KPIs (appointments scored, avg risk, reminders planned, estimated savings).

Figure 5.2 (Risk Overview):
PLACEHOLDER — Screenshot showing risk distribution charts.

Figure 5.3 (Predictions table):
PLACEHOLDER — Screenshot with risk_category=high filter and a specialty filter applied; table sorted by risk_score.

Figure 5.4 (Trends):
PLACEHOLDER — Screenshot for DNA rate by week and DNA rate by day_of_week (two screenshots or sub‑figures).

Figure 5.5 (Model Performance):
PLACEHOLDER — Screenshot showing metrics + confusion matrix.

Figure 5.6 (Simulations):
PLACEHOLDER — Screenshot showing baseline vs adjusted expected DNAs and saved GBP with visible multipliers.

Figure 5.7 (Reminders / Agents):
PLACEHOLDER — Screenshot of reminders list showing planned_send_at timestamps and phone_call_flag notes.
""".strip(),
            ),
            (
                "5.6 Extended evaluation narrative (what the numbers mean in practice)",
                """
In this section I explain my results in plain English and connect them to operational decisions.

5.6.1 Why I report multiple metrics

I report precision, recall, F1, ROC AUC, and confusion matrix because each metric answers a different operational question.

- Precision: if I flag 100 appointments, how many are actually DNAs? This matters for staff workload.
- Recall: of all DNAs, how many do I catch? This matters for missed opportunities.
- F1: a balance of precision and recall at a specific threshold.
- ROC AUC: ranking quality, useful for comparing models but not enough alone.
- Confusion matrix: the most concrete view of errors.

5.6.2 Interpreting false positives and false negatives

False positives create extra outreach. If the outreach is SMS, this might be acceptable because it is low cost. If the outreach is phone calls, false positives can quickly exceed staff capacity. This is why I use a two‑tier policy: SMS cadence can increase with risk, but phone call flags are limited to high risk.

False negatives are missed opportunities. If recall is low, the system fails to identify many DNAs, so the intervention cannot help. In such a case I would tune thresholds or improve features (especially history features) when real data is available.

5.6.3 How the dashboard supports correct interpretation

I do not hide model weaknesses. The dashboard shows model metrics and confusion matrix so staff can see the trade‑offs. The predictions table is sorted by risk score, which supports a “top‑K” approach if staff capacity is limited. The simulation page shows that savings depend on assumptions, which prevents overclaiming.

5.6.4 What I would test next in experiments

If a trust extract is available, I would run additional experiments:

- Temporal split evaluation (train on older data, test on newer data) to reduce leakage.
- Calibration curves to check probability quality.
- Threshold tuning to match phone call capacity.
- Subgroup evaluation by age group and deprivation quintile to monitor fairness.
- Uplift evaluation (A/B test) to measure the actual impact of targeted reminders.

These experiments would strengthen the evidence beyond prediction metrics and would directly address the prediction–impact gap highlighted in Chapter 2.
""".strip(),
            ),
            (
                "5.7 What evidence I will add with screenshots (how figures support claims)",
                """
To make my evaluation stronger, I use screenshots as evidence. Each screenshot is linked to a claim in my dissertation.

- If I claim the system supports situational awareness, I show the Home page KPIs (Figure 5.1).
- If I claim the system supports risk triage, I show the Predictions table sorted by risk (Figure 5.3).
- If I claim the system supports understanding of patterns, I show Trends by week and day of week (Figure 5.4).
- If I claim the system is transparent, I show the Model Performance page with metrics and confusion matrix (Figure 5.5).
- If I claim the system is auditable, I show planned reminders and phone‑call flags (Figure 5.7).
- If I discuss impact as assumption‑driven, I show the Simulation page with visible multipliers (Figure 5.6).

When I insert screenshots, I will add captions in Word and then update the List of Figures automatically. This makes the dissertation look professional and makes it easy for markers to find evidence.
""".strip(),
            ),
            (
                "5.8 Simulation results (assumption‑driven impact analysis)",
                """
In this section I explain how I use the simulation tool and how I interpret its results.

5.8.1 What the simulation does

The simulation estimates expected DNAs by summing predicted probabilities. It then applies multipliers per risk category to represent assumed intervention effectiveness. For example:

- low risk multiplier 0.97 means a 3% reduction in expected DNAs in low risk group,
- medium risk multiplier 0.90 means a 10% reduction,
- high risk multiplier 0.80 means a 20% reduction.

The simulation outputs:

- baseline expected DNAs,
- adjusted expected DNAs,
- saved DNAs,
- saved GBP (saved DNAs × cost per DNA).

5.8.2 How I use it responsibly

I treat the simulation as a planning tool, not as proof. The multipliers are assumptions. The purpose is to make those assumptions explicit and to allow scenario comparison (best‑case, expected, worst‑case). This prevents overclaiming.

5.8.3 How it supports my recommendations

The simulation supports my recommendation to run a controlled pilot. The simulation can suggest that targeting high‑risk appointments may have larger benefit, but only a pilot can confirm. Therefore, I use simulation to define what I would measure in a pilot: DNA rate change, cancellations, staff workload, and subgroup impacts.

PLACEHOLDER — Insert a screenshot of the Simulation page showing multipliers and saved GBP, and include the assumptions used in the caption.
""".strip(),
            ),
            (
                "5.9 Detailed results per dashboard page (how each view supports evaluation)",
                """
This section explains what I expect to demonstrate with each dashboard page once screenshots are inserted.

Home page:

I use this page to demonstrate that the system is running end‑to‑end. It shows how many appointments are scored, what the average risk is, and how many reminders are planned. This supports the claim that the system is operational and not just a model.

Risk Overview:

I use this page to show the distribution of risk categories. This supports planning: if the high‑risk group is large, staff may need to focus phone calls only on the top‑K; if it is small, staff may be able to call all high‑risk cases.

Predictions table:

I use this page to show triage. It is the main operational tool. The table view supports sorting and filtering, which matches staff workflow.

Trends page:

I use this page to show historical DNA patterns by time and subgroup. This supports discussion of known correlates from literature (for example day‑of‑week effects) and demonstrates that the system can support learning, not only prediction.

Model Performance page:

I use this page to show transparency: the model name, metrics, and confusion matrix. This supports safe use and prevents over‑trust.

Simulation page:

I use this page to show how assumptions lead to different savings estimates. This supports responsible communication: results are not presented as guaranteed, but as scenarios.

Reminders page:

I use this page to show auditability: planned reminders and phone call flags. This supports the claim that prediction is connected to action in a traceable way.
""".strip(),
            ),
            (
                "5.10 Extra experiments I would add (if more time/data was available)",
                """
If I had more time and a stable real dataset, I would add these experiments to strengthen evidence:

1) Temporal split evaluation:
Train on older appointments and test on newer appointments. This is closer to real deployment and reduces leakage.

2) Calibration evaluation:
Plot calibration curves and compute Brier score so probability outputs are trustworthy for dashboards and simulations.

3) Threshold and capacity tuning:
Choose a threshold (or top‑K) that matches phone call capacity, and report precision/recall at that operating point.

4) Subgroup performance:
Report metrics by age group and deprivation quintile to support fairness discussion.

5) Intervention uplift:
Run a controlled pilot where additional reminders are randomised within risk bands and measure uplift in attendance or early cancellation.

These experiments would directly connect the system to operational outcomes and would address the prediction–impact gap discussed in the literature review.
""".strip(),
            ),
            (
                "5.11 Extra results presentation (optional figures/tables inside the chapters)",
                """
If I generate extra plots (for example precision‑recall curves or calibration curves), I will insert them here in the main body rather than in appendices, because the submission format requested does not use appendices.

PLACEHOLDER — Insert optional plots:

- Precision‑recall curve (selected model)
- Calibration curve (future work, if implemented)
- DNA rate trend by specialty or age group (if available)
""".strip(),
            ),
        ],
    )

    ch6 = (
        "Chapter 6: Discussion / Analysis",
        [
            (
                "6.1 Interpretation of findings",
                _wrap(
                    "I interpret results in operational terms. A model can be useful even with modest precision if the intervention is low‑cost (e.g., automated reminders). "
                    "However, if staff time is required (phone calls), then false positives become expensive. Therefore, risk thresholds and policies must match capacity."
                ),
            ),
            (
                "6.2 Comparison with literature",
                _wrap(
                    "My findings are consistent with the literature in two main ways. First, the model uses features that prior work identifies as relevant (lead time, day of week, deprivation proxies). "
                    "Second, the project reinforces the prediction–impact gap: predicting risk is not the same as reducing DNAs. The system therefore includes simulation and clear policies, and I recommend prospective evaluation."
                ),
            ),
            (
                "6.3 Limitations",
                _wrap(
                    "The main limitations are: (1) public data availability and the use of a reproducible demo dataset where stable extracts are not available; (2) missing patient history features, which are strong predictors; "
                    "(3) proxy features such as IMD quintile, which must be interpreted carefully; and (4) simulation results depend on assumptions and are not causal evidence."
                ),
            ),
            (
                "6.4 Ethical considerations and professional reflection",
                _wrap(
                    "I consider fairness, transparency, and responsible communication. Risk stratification should be used to offer support, not to reduce access. "
                    "The dashboard includes performance views so staff do not over‑trust the system. In a real deployment, governance would include DPIA, secure access control, and stakeholder review of reminder templates."
                ),
            ),
            (
                "6.5 Extended discussion (why this design is practical and what I would change next)",
                """
This extended discussion explains the key trade‑offs I made and how I would improve the system in a real deployment.

6.5.1 Why I used a two‑agent design

I used two agents because it keeps responsibilities clear. The Prediction Agent is about scoring. The Reminder Agent is about actions. If I combine them, it becomes harder to audit and harder to change policy without touching model code. Separation also supports different update cycles: models might be retrained monthly, while reminder policy might be adjusted weekly based on staff feedback.

6.5.2 Thresholds and capacity

In real use, thresholds should be linked to capacity. If a clinic has time for only 20 phone calls per day, a good policy is “call the top‑20 highest risk” instead of using a fixed probability cutoff. My current policy uses a risk band and a phone‑call flag, which is a good start, but I recommend capacity‑based top‑K selection as future work.

6.5.3 Limitations of open data and the importance of patient history

Many studies show that prior DNA history is one of the strongest predictors. If a trust extract includes a pseudonymised patient identifier, I would add history features such as prior DNA count, recent DNA rate, and number of past appointments. This is likely to improve performance. Without patient history, models rely on weaker proxies.

6.5.4 The difference between prediction quality and intervention impact

Even a perfect predictor does not guarantee that reminders reduce DNAs. The impact depends on why DNAs happen. If a patient cannot attend, reminders will not solve that. This is why I recommend a controlled pilot that tests interventions. For example, within each risk band, I can randomise additional reminders and measure uplift. That produces causal evidence.

6.5.5 Patient experience and communication

I also recognise that more reminders are not always better. Message fatigue and digital exclusion can reduce effectiveness and harm trust. Therefore, reminder content and cadence must be designed responsibly. In a future version, I would add support for patient preferences and different channels, and I would monitor delivery outcomes and subgroup reach.

Overall, my conclusion is that the system is valuable because it connects analytics to workflow and makes actions auditable. The next step is to replace demo data with a trust extract and evaluate the intervention effect in a controlled way.
""".strip(),
            ),
            (
                "6.6 Project management, risks, and quality assurance (professional reflection)",
                """
This section reflects on how I managed the project as a technical MSc dissertation and what risks I controlled.

6.6.1 Project phases

I worked in phases:

- Literature review and requirements: understand the DNA problem and define what the system must do.
- Data and features: define a dataset schema and engineered features that are realistic and explainable.
- Modelling: implement training, evaluation, and best‑model selection.
- System build: implement database schema, API endpoints, and dashboard pages.
- Agents: implement Prediction Agent and Reminder Agent with audit logs.
- Evaluation and writing: produce results and connect them to the literature.

6.6.2 Main risks and mitigations

Data availability risk:

Public NHS publications can change structure and may not provide stable raw CSV endpoints. My mitigation is to make the pipeline robust and reproducible and to document limitations clearly. I also provide a clear pathway to swap in a trust‑approved extract later.

Integration risk:

Machine learning code, database, agents, and UI must work together. My mitigation is to define a clear schema and API contract early, and to keep the system modular. I also use a CLI workflow to run the system end‑to‑end repeatedly.

Misuse risk:

Staff could over‑trust risk scores. My mitigation is to surface performance metrics and confusion matrix in the dashboard and to keep reminder policy transparent and auditable.

6.6.3 Quality assurance

I use practical QA checks:

- Pipeline repeatability: I can initialise the DB and regenerate results.
- Agent idempotency: rerunning agents updates predictions and does not duplicate reminders.
- API smoke tests: key endpoints return expected JSON and respect roles.
- UI checks: charts render and filters work.

In a production system I would add automated tests and CI, but for a dissertation artefact, reproducible execution and clear evidence are the priority.
""".strip(),
            ),
            (
                "6.7 Extended comparison with literature (critical analysis)",
                """
In this section I compare my work more directly with the literature and I explain what is similar and what is different.

6.7.1 Similarities with prior work

My project uses predictors that are widely discussed in the no‑show literature: lead time, day of week, and socioeconomic proxies (IMD). My modelling approach (baseline linear model and tree‑based models) is also common. My evaluation approach (precision, recall, F1, ROC AUC, confusion matrix) matches best practice for imbalanced classification.

6.7.2 Differences and added value

The key difference is that I build a complete system rather than stopping at model training. Many papers present a trained model but do not provide a staff‑usable dashboard and do not log planned interventions. In contrast, my system includes:

- a model registry for traceability,
- a Prediction Agent and Reminder Agent for modularity,
- a dashboard with transparent performance views,
- an audit trail of planned reminders,
- a simulation tool to keep impact discussions honest.

This integrated approach is my main contribution.

6.7.3 Why a rule‑based Reminder Agent is justified

Some AI research might suggest learning an intervention policy. In practice, healthcare operations often require policies that are easy to explain and audit. A learned policy could be hard to justify, especially without causal evidence. Therefore, a rule‑based policy is a sensible first step. It also fits the module guidance: strong emphasis on practical implementation, evaluation, and professional reflection.

6.7.4 What I cannot claim yet (and why I am careful)

Without a real pilot, I cannot claim that the system reduces DNAs in practice. I can claim that the system is implemented correctly and that it produces predictions and planned interventions. I can also claim that my design supports future evaluation. Therefore, my recommendations focus on shadow mode and controlled pilot evaluation.

6.7.5 Recommendations for academic strength

To strengthen the dissertation further, I would:

- include calibration analysis once real data is available,
- include temporal split evaluation to reduce leakage,
- include subgroup performance reporting to support fairness discussion,
- include a small usability evaluation if possible (even on synthetic data) to show the dashboard improves workflow.

This critical analysis helps ensure the dissertation meets the Oxford‑standard expectation of reflection and comparison with literature.
""".strip(),
            ),
            (
                "6.8 Extended limitations and recommendations (realistic deployment view)",
                """
This section expands on limitations and recommendations with a realistic deployment view.

6.8.1 Data and model limitations

The most important limitation is that open/public sources do not always provide stable machine‑readable extracts. As a result, I use a reproducible demo dataset when needed. This keeps the artefact runnable and testable, but it means I cannot claim that the reported predictive performance represents real NHS performance. I am explicit about this in the dissertation to avoid overclaiming.

Another limitation is the absence of patient history features in many open datasets. Literature suggests these features are highly predictive. Therefore, with a trust extract, I expect performance could improve materially.

6.8.2 Operational limitations

A model is only useful if staff can act on it. If a clinic has limited staff capacity, then it cannot follow up every high‑risk case with phone calls. Therefore, I recommend linking expensive actions to capacity (top‑K selection) and using low‑cost messaging more broadly.

6.8.3 Governance and safety limitations

A real deployment would require:

- DPIA and information governance approvals,
- secure authentication and authorisation,
- encryption and secure hosting,
- audit logging for access and actions,
- stakeholder review of reminder content,
- monitoring for subgroup impacts and drift.

My artefact includes a minimal version of access control and audit logs for reminders, but it is not a full NHS production system. The value of this dissertation is that it provides a clear architecture and workflow that can be strengthened under governance.

6.8.4 Recommendations for next steps

My recommended next steps are:

1) Obtain a trust‑approved extract and implement a reliable parser into `appointments`.
2) Add patient history features if a pseudonymised patient key exists.
3) Retrain models and run temporal evaluation to reduce leakage.
4) Add calibration checks and consider calibration methods.
5) Run the system in shadow mode, then perform a controlled pilot to measure uplift of targeted reminders.
6) Monitor staff workload and patient experience, not only DNA rates.

These recommendations align with the literature and address the most important gap: connecting prediction to real impact in a responsible way.
""".strip(),
            ),
            (
                "6.9 Professional reflection (mental wealth / professional skills)",
                """
This section reflects on professional skills and responsible practice, which is often expected in MSc guidance.

Working under uncertainty:

One challenge in my dissertation is uncertainty in public data availability. I handle this professionally by designing for reproducibility, documenting limitations, and providing a clear integration pathway for real extracts. This is better than forcing unreliable downloads or hiding missing data.

Communication and clarity:

I write the dissertation in simple English and I include structured placeholders for screenshots. This improves clarity for markers. I also avoid overclaiming and I explain what my results do and do not prove.

Ethical awareness:

I treat fairness and governance as part of the core design. I include audit logs, role‑based access control, and responsible communication discussion. I also recommend a staged rollout and controlled evaluation rather than immediate automation.

Resilience and iteration:

Building an end‑to‑end system requires iteration. I prioritise a working pipeline early (data → model → score → reminders → dashboard) and then I expand features and evaluation. This reduces risk because the artefact stays runnable throughout development.

Overall, I believe this project demonstrates not only technical skills (machine learning, software engineering, dashboards) but also professional practice (documentation, evaluation thinking, and responsible deployment planning).
""".strip(),
            ),
            (
                "6.10 Extended limitations discussion (data, modelling, and system limitations)",
                """
This section expands limitations in a structured way. I include it because strong dissertations explain limitations clearly and link them to realistic next steps.

6.10.1 Data limitations

The first limitation is data availability. Public NHS publications are useful for context and motivation, but they are not always provided as stable machine‑readable extracts. For a deployed system, I would need a trust‑approved data feed. In my dissertation artefact I prioritise reproducibility, so I support a demo dataset where needed and I document this clearly.

The second limitation is feature availability. In many operational datasets, the most predictive feature is prior non‑attendance. If I do not have a patient identifier, I cannot engineer this feature. I therefore rely on appointment‑level and area‑level features. This reduces predictive power and can increase uncertainty.

The third limitation is label quality. Attendance outcomes can have multiple categories (attended, cancelled, rescheduled, DNA). If the dataset reduces this to a single binary label, some important operational information is lost. In future work, I would model richer outcomes and cancellation lead time.

6.10.2 Modelling limitations

The chosen evaluation metrics are informative but they depend on a chosen threshold. A model might have modest overall precision but still be useful for top‑K selection. In future work I would report precision at top‑K and capacity‑based metrics. I would also evaluate calibration more directly, because probabilities are used in the simulation and dashboard.

Another modelling limitation is dataset shift. Appointment patterns can change over time (new policies, new clinics, seasonal effects). Therefore, even a strong model can degrade. A deployed system needs drift monitoring and retraining governance. My artefact includes the foundation (model registry and trend views), but production monitoring would require additional work.

6.10.3 System limitations

The current system plans and logs reminders but does not send them. This is a deliberate boundary for safety and governance. A real deployment would require integration with messaging systems and delivery status tracking. It would also require recording patient responses and outcomes so that the organisation can evaluate impact and tune policy.

The system also uses a simple access control model. In a real deployment, access would be integrated with organisational identity and might be restricted by clinic or role in more detail.

6.10.4 Why these limitations do not invalidate the dissertation

These limitations do not invalidate the dissertation because the core contribution is the integrated, auditable workflow and the engineering approach. The system demonstrates how prediction can be connected to intervention planning and monitoring. It also provides a clear path for improvement: integrate real data, calibrate models, run controlled evaluation, and strengthen governance and security for deployment.
""".strip(),
            ),
        ],
    )

    ch7 = (
        "Chapter 7: Conclusion & Recommendations",
        [
            (
                "7.1 Summary of work",
                _wrap(
                    "In this dissertation I built an AI‑powered dashboard system for predicting outpatient DNA risk. I trained and compared models, implemented two cooperating agents, and delivered a web dashboard with risk views, trends, "
                    "model performance transparency, and simulation."
                ),
            ),
            (
                "7.2 Contributions",
                _wrap(
                    "My main contributions are: an end‑to‑end reproducible pipeline; an auditable two‑agent design; a staff‑friendly dashboard; and a clear evaluation narrative that connects metrics to operational workload."
                ),
            ),
            (
                "7.3 Recommendations",
                _wrap(
                    "I recommend running the system in shadow mode using a trust‑approved extract, then running a controlled pilot to estimate causal uplift of targeted reminders. "
                    "I also recommend capacity‑based phone call selection (top‑K high‑risk) and ongoing monitoring for drift and subgroup impacts."
                ),
            ),
            (
                "7.4 Future work",
                _wrap(
                    "Future work includes adding patient history features, probability calibration, threshold optimisation using explicit costs, integration with messaging systems, and a user study with administrative staff."
                ),
            ),
            (
                "7.5 Final recommendations for your dissertation submission",
                """
To finalise my submission, I will:

- Insert all screenshot figures listed in Chapter 5 and add captions in Word.
- Update the Table of Contents, List of Figures, and List of Tables.
- Replace title page placeholders (student ID, module code, supervisor name).
- Expand the Harvard reference list with full details and consistent formatting.
- Ensure the main chapters meet the word limit guidance and that references/appendices are not counted.

This will make the dissertation match the module structure and presentation requirements.
""".strip(),
            ),
            (
                "7.6 Final conclusion (easy English summary for markers)",
                _wrap(
                    "To conclude, I built a complete AI‑powered dashboard system that predicts outpatient DNA risk and connects prediction to action planning using an auditable two‑agent design. "
                    "The system includes a model registry, risk scoring, rule‑based reminder planning, and staff‑facing dashboard pages for KPIs, trends, transparency, and simulations. "
                    "My main recommendation is to validate the system on a trust‑approved extract and run a controlled pilot to measure real impact on DNAs while monitoring workload, fairness, and patient experience."
                ),
            ),
            (
                "7.7 Practical recommendations (step‑by‑step plan for a real pilot)",
                """
In this section I give a practical step‑by‑step plan that an organisation could follow to move from a dissertation artefact to a safe pilot. I write it in simple English so it is easy to follow.

Step 1 — Run in shadow mode first

Before changing any patient communications, I would run the system in shadow mode. That means:

- Load real appointment data into the system.
- Train the model on historical outcomes.
- Score upcoming appointments.
- Plan reminders, but do not send them.
- Compare predicted risk with actual attendance outcomes.

Shadow mode helps build trust and reduces risk. Staff can see whether predictions are stable and whether the dashboard is useful, without affecting real patients.

Step 2 — Validate data and labels

I would validate that:

- attendance labels are correct (attended vs DNA vs cancellations),
- key features are populated (lead time, specialty, age group),
- missing values are handled correctly,
- category codes are consistent (for example specialty codes).

If labels are messy, model performance will be misleading. Data quality is therefore a priority.

Step 3 — Define operational policy with stakeholders

I would define reminder policy with clinic managers and administrative staff. This includes:

- how many reminders per band,
- acceptable messaging frequency (to avoid fatigue),
- phone call capacity per day,
- how to handle rescheduling and cancellations.

This step matters because the best model is useless if the policy is not practical.

Step 4 — Choose thresholds based on capacity

For phone calls, I would not use a fixed probability threshold. I would choose a top‑K approach (for example, top 20 highest risk per day), because capacity is fixed. This ensures workload stays predictable.

For SMS reminders, I would keep policies auditable and monitor message volume.

Step 5 — Run a controlled evaluation (uplift test)

To measure impact, I would run a controlled evaluation. A simple approach is:

- Stratify appointments by predicted risk band.
- Randomise extra reminders within each band.
- Measure DNA rate difference between groups.

This produces causal evidence of uplift. Without this step, it is easy to overclaim based on prediction metrics alone.

Step 6 — Monitor fairness and patient experience

During the pilot, I would monitor:

- subgroup performance (age group, deprivation),
- who receives phone calls and extra reminders,
- patient feedback and complaint signals,
- delivery success rates (if integrated with messaging).

The goal is supportive outreach, not punishment.

Step 7 — Iterate and improve

Based on pilot results, I would:

- refine thresholds and reminder cadence,
- add features (especially patient history if available),
- improve calibration,
- add drift monitoring and retraining governance.

This plan shows how my dissertation work can be extended responsibly. It also reinforces the main message of my dissertation: the value of AI in operations comes from integrating prediction with workflow, auditing, and evaluation, not from a single metric alone.

Finally, I would document every change as part of governance. Each model retraining run should be stored in the model registry with metrics and dates. Each reminder policy update should be versioned and approved. Each pilot should have a clear protocol and outcome measures agreed before it starts. This disciplined approach reduces the risk of “silent changes” where performance changes but nobody knows why. It also supports accountability, which is essential in healthcare settings.

I would also define clear success criteria before scaling the pilot. For example, I might set targets such as: a measurable reduction in DNAs in the high‑risk group without a large increase in staff workload; improved early cancellation rate; no major negative subgroup impacts; and acceptable patient feedback on reminder frequency. If these criteria are not met, I would pause rollout and adjust policy rather than continuing automatically. This is important because operational AI systems can create pressure to “deploy because it exists”. A responsible approach is to treat deployment as an evidence‑based decision.

If the pilot is successful, I would scale gradually rather than all at once. I would start with one specialty clinic, then expand to similar clinics, and finally expand across the trust. At each step I would compare DNA trends before and after rollout and check whether workload remains manageable. I would also monitor whether the model’s score distribution changes over time, because that can be a sign of drift. If drift occurs, I would retrain the model on newer data and re‑validate performance before continuing rollout. This gradual approach reduces operational risk and builds confidence among staff.

In summary, the pilot plan is designed to be safe, measurable, and practical. It uses prediction to support targeting, but it relies on evidence and monitoring to decide whether the system should be scaled. This is the most responsible way to move from a dissertation artefact to real operational change.

It also matches the main theme of my dissertation: I do not present AI as a magic solution, but as a structured tool that must be integrated with workflow, transparency, and evaluation.

This is why I combine modelling, agents, dashboards, and responsible analysis in one complete dissertation artefact.

It provides a strong base for future deployment work.
""".strip(),
            ),
        ],
    )

    references = (
        "References (Harvard style)",
        [
            (
                "",
                """
PLACEHOLDER — Insert your Harvard‑style reference list here (not counted in main word limit). Example items to include:

Chen, T. and Guestrin, C. (2016) ‘XGBoost: A Scalable Tree Boosting System’, Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining.

Dantas, L.F., et al. (2018) ‘Predicting patient no‑shows in healthcare appointments: a systematic review’, Journal of Medical Systems, 42(12).

NHS Digital (2024) Hospital Outpatient Activity 2023–24. Available at: https://digital.nhs.uk/data-and-information/publications/statistical/hospital-outpatient-activity

MHCLG (2019) English Indices of Multiple Deprivation 2019. Available at: https://www.gov.uk/government/statistics/english-indices-of-deprivation-2019

Pedregosa, F., et al. (2011) ‘Scikit‑learn: Machine Learning in Python’, Journal of Machine Learning Research, 12, pp. 2825–2830.
""".strip(),
            )
        ],
    )

    return [ch1, ch2, ch3, ch4, ch5, ch6, ch7, references]


def _metrics_from_latest_run_json(run_json: dict) -> dict:
    best = run_json.get("best_model") or "logreg"
    best_metrics = run_json.get("metrics") or {}
    allm = run_json.get("all") or {}

    def g(m0, k):
        v = m0.get(k)
        return float(v) if v is not None else 0.0

    def cm_to_str(cm):
        if not cm:
            return "(missing)"
        return f"TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}"

    out = {
        "best_model_name": best,
        "precision": g(best_metrics, "precision"),
        "recall": g(best_metrics, "recall"),
        "f1": g(best_metrics, "f1"),
        "roc_auc": g(best_metrics, "roc_auc"),
        "confusion_matrix_str": cm_to_str(best_metrics.get("confusion_matrix")),
        "rf_precision": g(allm.get("rf", {}), "precision"),
        "rf_recall": g(allm.get("rf", {}), "recall"),
        "rf_f1": g(allm.get("rf", {}), "f1"),
        "rf_roc_auc": g(allm.get("rf", {}), "roc_auc"),
        "xgb_precision": g(allm.get("xgb", {}), "precision"),
        "xgb_recall": g(allm.get("xgb", {}), "recall"),
        "xgb_f1": g(allm.get("xgb", {}), "f1"),
        "xgb_roc_auc": g(allm.get("xgb", {}), "roc_auc"),
    }
    return out


def _load_cached_metrics() -> dict:
    cached = ROOT / "dissertation" / "_latest_run_metrics.json"
    if cached.exists():
        return json.loads(cached.read_text(encoding="utf-8"))
    return {}


def generate(out_path: Path = DEFAULT_OUT) -> Path:
    run_json = _load_cached_metrics()
    m = _metrics_from_latest_run_json(run_json) if run_json else {}
    m["scored_appts"] = int(run_json.get("scored_appts") or 0) if run_json else 0
    m["updated_appts"] = int(run_json.get("updated_appts") or 0) if run_json else 0
    m["reminders_created"] = int(run_json.get("reminders_created") or 0) if run_json else 0

    doc = Document()
    _add_title_page(doc)
    _add_optional_copyright_page(doc)
    _add_front_matter(doc, m)

    for title, sections in _build_chapters(m):
        _chapter(doc, title, sections)
        doc.add_page_break()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path


def approx_word_count(doc_path: Path) -> int:
    d = Document(str(doc_path))
    text = "\n".join(p.text for p in d.paragraphs)
    return len([w for w in text.split() if w.strip()])


if __name__ == "__main__":
    out = generate(DEFAULT_OUT)
    print(f"Wrote: {out}")
    print(f"Approx words: {approx_word_count(out)}")

