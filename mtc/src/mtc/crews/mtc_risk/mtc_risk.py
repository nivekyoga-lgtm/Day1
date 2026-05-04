from pathlib import Path

from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task


BASE_DIR = Path(__file__).resolve().parent

ollama_llm = LLM(
    model="ollama/gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0.2,
    timeout=300,
)


@CrewBase
class Mtc_Risk:
    agents_config = str(BASE_DIR / "config" / "agents.yaml")
    tasks_config = str(BASE_DIR / "config" / "tasks.yaml")

    @agent
    def mtc_risk_planner(self) -> Agent:
         return Agent(
            config=self.agents_config["mtc_risk_planner"],
            llm=ollama_llm,
            verbose=True,
            allow_delegation=False,
            )

    @task
    def mtc_risk_task(self) -> Task:
        return Task(
            config=self.tasks_config["mtc_risk_task"],
            agent=self.mtc_risk_planner(),
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=[self.mtc_risk_planner()],
            tasks=[self.mtc_risk_task()],
            process=Process.sequential,
            verbose=True,
        )
