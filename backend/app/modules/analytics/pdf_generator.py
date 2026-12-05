"""
VisionForge AI PDF Report Generator
Creates professional PDF research reports for benchmark results.
"""

import json
from datetime import datetime
from typing import Dict, Any, Optional, List
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY


class VisionForgePDFGenerator:
    """Generate professional PDF research reports for VisionForge AI evaluations."""

    def __init__(self, title: str = "VisionForge AI Benchmark Report"):
        self.title = title
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Define custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name="CustomTitle",
            parent=self.styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold"
        ))

        self.styles.add(ParagraphStyle(
            name="SectionHead",
            parent=self.styles["Heading2"],
            fontSize=14,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=12,
            spaceBefore=12,
            fontName="Helvetica-Bold"
        ))

        self.styles.add(ParagraphStyle(
            name="BodyText",
            parent=self.styles["Normal"],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=10
        ))

    def generate_pdf(
        self,
        output_path: str,
        evaluation_result: Dict[str, Any],
        dataset_info: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate comprehensive PDF report.

        Args:
            output_path: Path to write PDF file
            evaluation_result: Evaluation engine output
            dataset_info: Optional dataset metadata

        Returns:
            Path to generated PDF
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        story = []

        # Title Page
        story.extend(self._build_title_page(evaluation_result, dataset_info))
        story.append(PageBreak())

        # Executive Summary
        story.extend(self._build_executive_summary(evaluation_result))
        story.append(PageBreak())

        # Methodology
        story.extend(self._build_methodology(evaluation_result, dataset_info))
        story.append(PageBreak())

        # Results Overview
        story.extend(self._build_results_overview(evaluation_result))
        story.append(PageBreak())

        # Detailed Metrics
        story.extend(self._build_detailed_metrics(evaluation_result))
        story.append(PageBreak())

        # Category Analysis
        if "comprehensive_metrics" in evaluation_result and "per_category" in evaluation_result["comprehensive_metrics"]:
            story.extend(self._build_category_analysis(evaluation_result))
            story.append(PageBreak())

        # Difficulty Analysis
        if "comprehensive_metrics" in evaluation_result and "per_difficulty" in evaluation_result["comprehensive_metrics"]:
            story.extend(self._build_difficulty_analysis(evaluation_result))
            story.append(PageBreak())

        # Failure Analysis
        if "comprehensive_metrics" in evaluation_result and "failure_analysis" in evaluation_result["comprehensive_metrics"]:
            story.extend(self._build_failure_analysis(evaluation_result))
            story.append(PageBreak())

        # Recommendations
        story.extend(self._build_recommendations(evaluation_result))

        # Build PDF
        doc.build(story)
        return output_path

    def _build_title_page(
        self,
        evaluation_result: Dict[str, Any],
        dataset_info: Optional[Dict[str, Any]] = None
    ) -> List:
        """Build title page with header information."""
        story = []

        # Spacer
        story.append(Spacer(1, 1*inch))

        # Title
        story.append(Paragraph(
            "VisionForge AI",
            self.styles["CustomTitle"]
        ))

        story.append(Spacer(1, 0.3*inch))

        # Subtitle
        story.append(Paragraph(
            "Synthetic Visual Intelligence & Multimodal Benchmark Factory",
            self.styles["Heading3"]
        ))

        story.append(Spacer(1, 0.5*inch))

        # Report title
        story.append(Paragraph(
            "Benchmark Evaluation Report",
            self.styles["Heading2"]
        ))

        story.append(Spacer(1, 0.3*inch))

        # Metadata table
        model_name = evaluation_result.get("model_name", "Unknown")
        provider = evaluation_result.get("model_provider", "unknown").upper()
        is_demo = evaluation_result.get("is_demo", False)
        demo_label = " (DEMO MODE)" if is_demo else ""

        metadata = [
            ["Model Evaluated:", f"{model_name}{demo_label}"],
            ["Provider:", provider],
            ["Total Evaluations:", str(evaluation_result.get("total_tasks", 0))],
            ["Report Date:", datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")],
        ]

        if dataset_info:
            metadata.insert(0, ["Dataset:", dataset_info.get("name", "Unknown")])

        metadata_table = Table(metadata, colWidths=[2*inch, 4*inch])
        metadata_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e2e8f0")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ]))

        story.append(metadata_table)
        return story

    def _build_executive_summary(self, evaluation_result: Dict[str, Any]) -> List:
        """Build executive summary section."""
        story = []

        story.append(Paragraph("Executive Summary", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.2*inch))

        # Key metrics
        summary = evaluation_result.get("comprehensive_metrics", {}).get("summary", {})
        accuracy = summary.get("overall_accuracy", 0.0)
        ci = summary.get("confidence_interval_95", {})
        ci_text = f"{ci.get('lower', 0.0):.4f} - {ci.get('upper', 0.0):.4f}" if ci else "N/A"
        total_evals = summary.get("total_evaluations", 0)
        cost = summary.get("total_cost_usd", 0.0)

        summary_text = (
            f"This report presents comprehensive evaluation results for <b>{evaluation_result.get('model_name', 'Unknown')}</b> "
            f"({evaluation_result.get('model_provider', 'unknown').upper()}) "
            f"across {total_evals} visual reasoning tasks. "
            f"The model achieved an overall accuracy of <b>{accuracy*100:.2f}%</b> (95% CI: [{ci_text}]) "
            f"with a total evaluation cost of <b>${cost:.4f}</b>. "
            f"This benchmark tests visual intelligence across five core capabilities: "
            f"Object Identification, Component Counting, Spatial Reasoning, Anomaly Detection, and Structural Relationships."
        )

        is_demo = evaluation_result.get("is_demo", False)
        if is_demo:
            summary_text += (
                f" <font color='red'><b>NOTE: These results are from DEMO/SIMULATOR MODE "
                f"and are for testing and demonstration only. Real model API keys are not configured.</b></font>"
            )

        story.append(Paragraph(summary_text, self.styles["BodyText"]))
        story.append(Spacer(1, 0.2*inch))

        return story

    def _build_methodology(
        self,
        evaluation_result: Dict[str, Any],
        dataset_info: Optional[Dict[str, Any]] = None
    ) -> List:
        """Build methodology section."""
        story = []

        story.append(Paragraph("Methodology", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        methodology_text = (
            "VisionForge AI employs a rigorous synthetic benchmark methodology to evaluate frontier multimodal models. "
            "The evaluation pipeline consists of the following components:<br/><br/>"
            "<b>1. Synthetic Scene Generation:</b> Parametrically controlled scenes from manufacturing, retail, PCB, and aerospace domains "
            "with deterministic defect injection (missing components, misplacement, orientation inversion, occlusion, lighting variation).<br/><br/>"
            "<b>2. Deterministic Ground Truth:</b> Reference answers computed exclusively from scene graph metadata without LLM involvement, "
            "ensuring zero circular evaluation and preventing ground truth leakage.<br/><br/>"
            "<b>3. Task Validation:</b> Seven-factor validation pipeline ensuring image quality, scene graph consistency, bounding box validity, "
            "question clarity, answer determinism, and visual evidence sufficiency (minimum 25% visibility required).<br/><br/>"
            "<b>4. Model Evaluation:</b> Multimodal models are presented with images and questions, and responses are normalized and compared "
            "against deterministic ground truth using strict answer matching rules.<br/><br/>"
            "<b>5. Metric Aggregation:</b> Comprehensive metrics including accuracy, precision, recall, F1-score, latency percentiles, "
            "cost-effectiveness, and category/difficulty-stratified analysis."
        )

        story.append(Paragraph(methodology_text, self.styles["BodyText"]))
        story.append(Spacer(1, 0.2*inch))

        return story

    def _build_results_overview(self, evaluation_result: Dict[str, Any]) -> List:
        """Build results overview section."""
        story = []

        story.append(Paragraph("Results Overview", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        summary = evaluation_result.get("comprehensive_metrics", {}).get("summary", {})
        accuracy = summary.get("overall_accuracy", 0.0)
        correct = summary.get("correct_answers", 0)
        total = summary.get("total_evaluations", 0)
        cost = summary.get("total_cost_usd", 0.0)

        latency = evaluation_result.get("comprehensive_metrics", {}).get("latency", {})
        mean_latency = latency.get("mean", 0.0)
        p95_latency = latency.get("p95", 0.0)
        p99_latency = latency.get("p99", 0.0)

        # Results table
        results_data = [
            ["Metric", "Value"],
            ["Accuracy", f"{accuracy*100:.2f}%"],
            ["Correct Answers", f"{correct}/{total}"],
            ["Total Cost (USD)", f"${cost:.6f}"],
            ["Mean Latency (ms)", f"{mean_latency:.2f}"],
            ["P95 Latency (ms)", f"{p95_latency:.2f}"],
            ["P99 Latency (ms)", f"{p99_latency:.2f}"],
        ]

        results_table = Table(results_data, colWidths=[2.5*inch, 2*inch])
        results_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 11),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f1f5f9")),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
        ]))

        story.append(results_table)
        story.append(Spacer(1, 0.2*inch))

        return story

    def _build_detailed_metrics(self, evaluation_result: Dict[str, Any]) -> List:
        """Build detailed metrics section."""
        story = []

        story.append(Paragraph("Detailed Performance Metrics", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        cm = evaluation_result.get("comprehensive_metrics", {})
        cost_metrics = cm.get("cost_effectiveness", {})

        metrics_text = (
            f"<b>Accuracy Metrics:</b><br/>"
            f"Overall accuracy: {cm.get('summary', {}).get('overall_accuracy', 0)*100:.2f}%<br/>"
            f"95% Confidence Interval: [{cm.get('summary', {}).get('confidence_interval_95', {}).get('lower', 0):.4f}, "
            f"{cm.get('summary', {}).get('confidence_interval_95', {}).get('upper', 0):.4f}]<br/>"
            f"Mean Absolute Error (numeric): {cm.get('accuracy_metrics', {}).get('mae', 0):.4f}<br/><br/>"
            f"<b>Cost Effectiveness Metrics:</b><br/>"
            f"Cost per evaluation: ${cost_metrics.get('cost_per_evaluation', 0):.6f}<br/>"
            f"Cost per correct answer: ${cost_metrics.get('cost_per_correct_answer', 0):.6f}<br/>"
            f"Accuracy per dollar: {cost_metrics.get('accuracy_per_dollar', 0):.2f}%<br/>"
            f"Evaluations per dollar: {cost_metrics.get('evaluations_per_dollar', 0):.1f}<br/>"
        )

        story.append(Paragraph(metrics_text, self.styles["BodyText"]))
        story.append(Spacer(1, 0.2*inch))

        return story

    def _build_category_analysis(self, evaluation_result: Dict[str, Any]) -> List:
        """Build category-wise analysis section."""
        story = []

        story.append(Paragraph("Performance by Question Category", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        cm = evaluation_result.get("comprehensive_metrics", {})
        per_category = cm.get("per_category", {})

        if per_category:
            cat_data = [["Category", "Accuracy", "Precision", "Recall", "F1-Score", "Samples"]]
            for cat, metrics in per_category.items():
                cat_data.append([
                    cat.capitalize(),
                    f"{metrics.get('accuracy', 0)*100:.2f}%",
                    f"{metrics.get('precision', 0):.4f}",
                    f"{metrics.get('recall', 0):.4f}",
                    f"{metrics.get('f1', 0):.4f}",
                    str(metrics.get('sample_size', 0))
                ])

            cat_table = Table(cat_data, colWidths=[1.3*inch, 1*inch, 1*inch, 1*inch, 1*inch, 0.7*inch])
            cat_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
            ]))

            story.append(cat_table)
        else:
            story.append(Paragraph("No category data available.", self.styles["BodyText"]))

        story.append(Spacer(1, 0.2*inch))
        return story

    def _build_difficulty_analysis(self, evaluation_result: Dict[str, Any]) -> List:
        """Build difficulty-wise analysis section."""
        story = []

        story.append(Paragraph("Performance by Difficulty Level", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        cm = evaluation_result.get("comprehensive_metrics", {})
        per_difficulty = cm.get("per_difficulty", {})

        if per_difficulty:
            diff_data = [["Difficulty", "Accuracy", "Precision", "Recall", "F1-Score", "Samples"]]
            for diff, metrics in sorted(per_difficulty.items()):
                diff_data.append([
                    diff.capitalize(),
                    f"{metrics.get('accuracy', 0)*100:.2f}%",
                    f"{metrics.get('precision', 0):.4f}",
                    f"{metrics.get('recall', 0):.4f}",
                    f"{metrics.get('f1', 0):.4f}",
                    str(metrics.get('sample_size', 0))
                ])

            diff_table = Table(diff_data, colWidths=[1.3*inch, 1*inch, 1*inch, 1*inch, 1*inch, 0.7*inch])
            diff_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
            ]))

            story.append(diff_table)
        else:
            story.append(Paragraph("No difficulty data available.", self.styles["BodyText"]))

        story.append(Spacer(1, 0.2*inch))
        return story

    def _build_failure_analysis(self, evaluation_result: Dict[str, Any]) -> List:
        """Build failure analysis section."""
        story = []

        story.append(Paragraph("Failure Analysis", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        cm = evaluation_result.get("comprehensive_metrics", {})
        failure_analysis = cm.get("failure_analysis", {})

        if failure_analysis:
            failures = failure_analysis.get("failure_categories", {})
            failure_rate = failure_analysis.get("failure_rate", 0.0)

            analysis_text = f"<b>Overall Failure Rate:</b> {failure_rate*100:.2f}%<br/><br/>"

            if failures:
                analysis_text += "<b>Failure Categories:</b><br/>"
                for cat, count in sorted(failures.items(), key=lambda x: x[1], reverse=True):
                    pct = (count / sum(failures.values()) * 100) if sum(failures.values()) > 0 else 0
                    analysis_text += f"&nbsp;&nbsp;• {cat}: {count} ({pct:.1f}%)<br/>"

            top_failure = failure_analysis.get("top_failure", "none")
            if top_failure != "none":
                analysis_text += f"<br/><b>Primary Failure Mode:</b> {top_failure}"

            story.append(Paragraph(analysis_text, self.styles["BodyText"]))
        else:
            story.append(Paragraph("No failure data available.", self.styles["BodyText"]))

        story.append(Spacer(1, 0.2*inch))
        return story

    def _build_recommendations(self, evaluation_result: Dict[str, Any]) -> List:
        """Build recommendations section."""
        story = []

        story.append(Paragraph("Conclusions & Recommendations", self.styles["SectionHead"]))
        story.append(Spacer(1, 0.1*inch))

        accuracy = evaluation_result.get("comprehensive_metrics", {}).get("summary", {}).get("overall_accuracy", 0.0)
        is_demo = evaluation_result.get("is_demo", False)

        recommendations = (
            "<b>Summary:</b><br/>"
            f"The {evaluation_result.get('model_name', 'model')} demonstrated "
        )

        if accuracy > 0.85:
            recommendations += "strong performance on this benchmark, achieving high accuracy across visual reasoning tasks."
        elif accuracy > 0.70:
            recommendations += "moderate performance, with room for improvement in specific task categories."
        else:
            recommendations += "challenges in visual reasoning tasks, suggesting potential blind spots in spatial or anomaly detection."

        recommendations += (
            "<br/><br/><b>Recommended Next Steps:</b><br/>"
            "&nbsp;&nbsp;• Review failure categories to identify systematic blind spots<br/>"
            "&nbsp;&nbsp;• Conduct adversarial perturbation analysis on weakest categories<br/>"
            "&nbsp;&nbsp;• Increase evaluation on difficult scenarios (hard difficulty tier)<br/>"
            "&nbsp;&nbsp;• Compare results with other frontier models for relative ranking<br/>"
            "&nbsp;&nbsp;• Analyze latency and cost trade-offs for production deployment<br/>"
        )

        if is_demo:
            recommendations += (
                "<br/><b>NOTE:</b> These results are from DEMO MODE using simulated model responses. "
                "Replace with real API keys (GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY) for authentic benchmark results."
            )

        story.append(Paragraph(recommendations, self.styles["BodyText"]))
        story.append(Spacer(1, 0.3*inch))

        # Footer
        footer_text = (
            f"<i>VisionForge AI Benchmark Report<br/>"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}<br/>"
            f"Run ID: {evaluation_result.get('run_id', 'unknown')}</i>"
        )
        story.append(Paragraph(footer_text, self.styles["Normal"]))

        return story
