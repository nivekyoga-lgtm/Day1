from tasks.celery_app import app
from src.mtc.crews.mtc_metode.mtc_metode import Mtc_Metode
from src.mtc.crews.mtc_risk.mtc_risk import Mtc_Risk

from pathlib import Path
from datetime import datetime
import logging
import traceback
import re

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def save_result_to_markdown(topic, metode_topic, metode_result, risk_topic, risk_result) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = slugify(topic)[:60] or "research_result"
    file_name = f"research_{safe_topic}_{timestamp}.md"
    file_path = OUTPUT_DIR / file_name

    markdown_content = f"""# Hasil Maintenance Analysis

## Topic Utama
{topic}

---

## Crew 1: Maintenance Method Analysis
### Topic
{metode_topic}

### Result
{metode_result}

---

## Crew 2: Risk Analysis (K3 & Equipment Risk)
### Topic
{risk_topic}

### Result
{risk_result}

---

Generated at: {timestamp}
"""

    file_path.write_text(markdown_content, encoding="utf-8")
    return str(file_path)


@app.task(bind=True, name="research")
def research(self, topic: str):
    try:
        self.update_state(state="RUNNING", meta={"step": "starting", "topic": topic})

        metode_topic = f"Analisis metode maintenance sistem listrik pada: {topic}"
        risk_topic = f"Analisis risiko K3 listrik dan kerusakan equipment pada: {topic}"

    
        metode_result = Mtc_Metode().crew().kickoff(
            inputs={"topic": metode_topic}
        )

        risk_result = Mtc_Risk().crew().kickoff(
            inputs={
                "topic": risk_topic,
                "metode_result": str(metode_result)
            }
        )

        md_file_path = save_result_to_markdown(
            topic=topic,
            metode_topic=metode_topic,
            metode_result=str(metode_result),
            risk_topic=risk_topic,
            risk_result=str(risk_result),
        )

        return {
            "status": "success",
            "topic": topic,
            "markdown_file": md_file_path,
            "crew_1": {
                "name": "Mtc_Metode",
                "result": str(metode_result)
            },
            "crew_2": {
                "name": "Mtc_Risk",
                "based_on": "Mtc_Metode output",
                "result": str(risk_result)
            },
        }

    except Exception as e:
        logger.error(
            f"Task failed: {str(e)}\n{traceback.format_exc()}"
        )
        return {
            "status": "error",
            "topic": topic,
            "message": str(e),
            "error_type": type(e).__name__
        }