import os
from datetime import datetime, timezone
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.project import Project
from app.models.session import TestingSession
from app.models.test_case import TestCase
from app.models.execution import TestExecution
from app.models.analysis import TestAnalysis

class ReportService:
    @staticmethod
    def generate_pdf_report(session_id: str, db: Session) -> Path:
        """
        Generates a comprehensive PDF report for a testing session using ReportLab.
        Returns the absolute Path of the generated PDF.
        """
        session = db.query(TestingSession).filter(TestingSession.id == session_id).first()
        if not session:
            raise ValueError(f"Testing session {session_id} not found.")

        project = db.query(Project).filter(Project.id == session.project_id).first()
        analyses = db.query(TestAnalysis).filter(TestAnalysis.session_id == session_id).all()
        executions = db.query(TestExecution).filter(TestExecution.session_id == session_id).all()

        report_filename = f"report_session_{session_id}.pdf"
        report_path = Path(settings.REPORTS_DIR) / report_filename

        doc = SimpleDocTemplate(
            str(report_path),
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#0f172a"),
            fontName="Helvetica-Bold",
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            "DocSubTitle",
            parent=styles["Normal"],
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#475569"),
            spaceAfter=15
        )
        h2_style = ParagraphStyle(
            "Heading2Custom",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1e293b"),
            fontName="Helvetica-Bold",
            spaceBefore=14,
            spaceAfter=8
        )
        body_style = ParagraphStyle(
            "BodyCustom",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#334155")
        )
        bold_cell_style = ParagraphStyle(
            "BoldCell",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            fontName="Helvetica-Bold",
            textColor=colors.HexColor("#0f172a")
        )

        elements = []

        # Header Title
        elements.append(Paragraph("AI-Based Flaky Test Detection System", title_style))
        elements.append(Paragraph("Automated Project Verification & Flakiness Diagnostic Report", subtitle_style))
        elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563eb"), spaceAfter=15))

        # Project & Session Metadata Table
        passed_execs = sum(1 for e in executions if e.status == "passed")
        failed_execs = sum(1 for e in executions if e.status in ("failed", "error"))
        flaky_tests = [a for a in analyses if a.classification == "Suspected Flaky Test"]
        failing_tests = [a for a in analyses if a.classification == "Consistently Failing Test"]
        stable_tests = [a for a in analyses if a.classification == "Stable Passing Test"]

        started_str = session.started_at.strftime("%Y-%m-%d %H:%M:%S UTC") if session.started_at else "N/A"
        completed_str = session.completed_at.strftime("%Y-%m-%d %H:%M:%S UTC") if session.completed_at else "In Progress"

        meta_data = [
            [Paragraph("Project Name:", bold_cell_style), Paragraph(project.project_name if project else "N/A", body_style),
             Paragraph("Session ID:", bold_cell_style), Paragraph(session.id[:8] + "...", body_style)],
            [Paragraph("Language:", bold_cell_style), Paragraph(project.detected_language if project else "N/A", body_style),
             Paragraph("Framework:", bold_cell_style), Paragraph(project.detected_framework.capitalize() if project else "N/A", body_style)],
            [Paragraph("Repetition Count:", bold_cell_style), Paragraph(str(session.repetition_count), body_style),
             Paragraph("Session Status:", bold_cell_style), Paragraph(session.session_status.upper(), body_style)],
            [Paragraph("Started At:", bold_cell_style), Paragraph(started_str, body_style),
             Paragraph("Completed At:", bold_cell_style), Paragraph(completed_str, body_style)]
        ]

        meta_table = Table(meta_data, colWidths=[110, 155, 110, 155])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#1e293b")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 15))

        # Metrics Summary Cards Table
        elements.append(Paragraph("Executive Test Summary", h2_style))
        summary_data = [
            [
                Paragraph("<b>Total Test Cases</b>", bold_cell_style),
                Paragraph("<b>Total Executions</b>", bold_cell_style),
                Paragraph("<b>Passed Runs</b>", bold_cell_style),
                Paragraph("<b>Failed Runs</b>", bold_cell_style),
                Paragraph("<b>Suspected Flaky</b>", bold_cell_style)
            ],
            [
                Paragraph(f"<font size=13 color='#0f172a'><b>{len(analyses)}</b></font>", body_style),
                Paragraph(f"<font size=13 color='#0f172a'><b>{len(executions)}</b></font>", body_style),
                Paragraph(f"<font size=13 color='#16a34a'><b>{passed_execs}</b></font>", body_style),
                Paragraph(f"<font size=13 color='#dc2626'><b>{failed_execs}</b></font>", body_style),
                Paragraph(f"<font size=13 color='#d97706'><b>{len(flaky_tests)}</b></font>", body_style)
            ]
        ]
        summary_table = Table(summary_data, colWidths=[105, 105, 105, 105, 110])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
            ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#ffffff")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#94a3b8")),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 15))

        # Flaky Tests Section
        elements.append(Paragraph(f"Suspected Flaky Tests ({len(flaky_tests)})", h2_style))
        if flaky_tests:
            flaky_table_data = [
                [
                    Paragraph("<b>Test Name</b>", bold_cell_style),
                    Paragraph("<b>Failure Rate</b>", bold_cell_style),
                    Paragraph("<b>Avg Duration</b>", bold_cell_style),
                    Paragraph("<b>Std Dev</b>", bold_cell_style),
                    Paragraph("<b>Possible Reason</b>", bold_cell_style)
                ]
            ]
            for ft in flaky_tests:
                tc = db.query(TestCase).filter(TestCase.id == ft.test_case_id).first()
                tname = tc.test_name if tc else "Unknown Test"
                flaky_table_data.append([
                    Paragraph(f"<b>{tname}</b>", body_style),
                    Paragraph(f"{ft.failure_rate * 100:.1f}%", body_style),
                    Paragraph(f"{ft.average_duration:.3f}s", body_style),
                    Paragraph(f"±{ft.duration_variation:.2f}s", body_style),
                    Paragraph(ft.possible_reason or "Inconsistent execution results", body_style)
                ])

            flaky_tbl = Table(flaky_table_data, colWidths=[130, 70, 70, 60, 200])
            flaky_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#fef3c7")),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fde68a")),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#f59e0b")),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            elements.append(flaky_tbl)
        else:
            elements.append(Paragraph("<i>No flaky tests were detected in this session. All executed tests produced consistent outcomes.</i>", body_style))

        elements.append(Spacer(1, 15))

        # Consistently Failing Tests Section
        elements.append(Paragraph(f"Consistently Failing Tests ({len(failing_tests)})", h2_style))
        if failing_tests:
            failing_table_data = [
                [
                    Paragraph("<b>Test Name</b>", bold_cell_style),
                    Paragraph("<b>Failure Rate</b>", bold_cell_style),
                    Paragraph("<b>Possible Reason</b>", bold_cell_style),
                    Paragraph("<b>Suggested Investigation</b>", bold_cell_style)
                ]
            ]
            for ft in failing_tests:
                tc = db.query(TestCase).filter(TestCase.id == ft.test_case_id).first()
                tname = tc.test_name if tc else "Unknown Test"
                failing_table_data.append([
                    Paragraph(f"<b>{tname}</b>", body_style),
                    Paragraph(f"{ft.failure_rate * 100:.1f}%", body_style),
                    Paragraph(ft.possible_reason or "Execution failed across all runs", body_style),
                    Paragraph(ft.suggested_investigation or "Review traceback in execution logs", body_style)
                ])

            fail_tbl = Table(failing_table_data, colWidths=[140, 60, 160, 170])
            fail_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#fee2e2")),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#fecaca")),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#ef4444")),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            elements.append(fail_tbl)
        else:
            elements.append(Paragraph("<i>No consistently failing tests were detected.</i>", body_style))

        elements.append(Spacer(1, 15))

        # Complete Test Inventory Table
        elements.append(Paragraph("Complete Test Classification Inventory", h2_style))
        all_tests_data = [
            [
                Paragraph("<b>Test Name</b>", bold_cell_style),
                Paragraph("<b>Classification</b>", bold_cell_style),
                Paragraph("<b>Failure Rate</b>", bold_cell_style),
                Paragraph("<b>Avg Duration</b>", bold_cell_style),
                Paragraph("<b>Anomaly Score</b>", bold_cell_style)
            ]
        ]
        for a in analyses:
            tc = db.query(TestCase).filter(TestCase.id == a.test_case_id).first()
            tname = tc.test_name if tc else "Unknown"
            all_tests_data.append([
                Paragraph(tname, body_style),
                Paragraph(f"<b>{a.classification}</b>", body_style),
                Paragraph(f"{a.failure_rate * 100:.1f}%", body_style),
                Paragraph(f"{a.average_duration:.3f}s", body_style),
                Paragraph(f"{a.anomaly_score:.2f}", body_style)
            ])

        all_tbl = Table(all_tests_data, colWidths=[180, 140, 70, 70, 70])
        all_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(all_tbl)
        elements.append(Spacer(1, 15))

        # Final Testing Summary & Recommendations
        elements.append(Paragraph("Final Testing Summary & Recommendations", h2_style))
        recommendations = [
            "1. Suspected flaky tests should be quarantined or refactored before merging to prevent false pipeline failures.",
            "2. Replace time.sleep() and fixed delays with explicit condition polling and reactive assertions.",
            "3. Ensure all external network endpoints, APIs, and databases are mocked or run against dedicated in-memory fixtures.",
            "4. Eliminate cross-test state leakage by properly resetting global singletons and shared caches between test cases."
        ]
        for rec in recommendations:
            elements.append(Paragraph(rec, body_style))
            elements.append(Spacer(1, 4))

        # Build document
        doc.build(elements)
        return report_path
