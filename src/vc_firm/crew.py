import os

from crewai import Agent, Crew, Process, Task, LLM
from crewai.tools import tool

from vc_firm.grounding import warning
from vc_firm.tools import research

EVIDENCE: list[str] = []      # everything the tools returned in this run


def _record(text: str) -> str:
    EVIDENCE.append(text)
    return text


@tool("Competitor Database")
def competitor_database_tool(search_query: str) -> str:
    """Find launched products in a category. Input: two or three plain words, e.g. 'expense tracker'."""
    return _record(research.competitors(search_query))


@tool("Tech Stack Analyzer")
def tech_analyzer_tool(tech_claim: str) -> str:
    """Count public code for claimed technologies. Input: comma separated terms, e.g. 'computer vision, drones'."""
    return _record(research.technology(tech_claim))


@tool("Public Mentions")
def mentions_tool(company_name: str) -> str:
    """Find what people say about a company on Hacker News. Input: the company name only."""
    return _record(research.public_mentions(company_name))


local_llm = LLM(
    model=os.getenv("VC_MODEL", "ollama/llama3.2"),
    base_url=os.getenv("VC_BASE_URL", "http://localhost:11434"),
)
RULE = " Use only facts from the pitch and the tool results. If something is missing, write 'not available'. Never invent a number."

class VcFirmCrew():
    """Ultimate 7-Agent VC Firm"""

    # --- THE AGENTS ---

    def financial_parser(self) -> Agent:
        return Agent(
            role="Principal Financial Auditor",
            goal="Extract exact financial metrics from the startup's pitch data.",
            backstory="You are a meticulous auditor. You find burn rates, valuations, and asks without making assumptions.",
            verbose=True,
            llm=local_llm
        )

    def market_researcher(self) -> Agent:
        return Agent(
            role="Market Research Analyst",
            goal="Find out if the startup's core product has too much competition.",
            backstory="You ALWAYS use your 'Competitor Database' tool to check market saturation.",
            verbose=True,
            llm=local_llm,
            tools=[competitor_database_tool]
        )

    def tech_engineer(self) -> Agent:
        return Agent(
            role="Technical Due Diligence Engineer",
            goal="Evaluate if the startup's technology is real or fake.",
            backstory="You are a careful senior engineer. You judge only technology the pitch actually claims. You ALWAYS use your 'Tech Stack Analyzer' tool to call out fake tech buzzwords.",
            verbose=True,
            llm=local_llm,
            tools=[tech_analyzer_tool]
        )

    def social_analyst(self) -> Agent:
        return Agent(
            role="Social Traction Analyst",
            goal="Report what the public actually says, or that nobody has said anything.",
            backstory="You are a marketing expert. You ALWAYS use your 'Public Mentions' to see if people actually want to buy this product.",
            verbose=True,
            llm=local_llm,
            tools=[mentions_tool]
        )

    def risk_assessor(self) -> Agent:
        return Agent(
            role="Risk Assessment Director",
            goal="Compile financials, market, tech, and social data to flag massive risks.",
            backstory="You are a highly skeptical VC risk analyst. You synthesize everyone's reports into a brutal list of red flags.",
            verbose=True,
            llm=local_llm
        )

    def investment_writer(self) -> Agent:
        return Agent(
            role="Investment Committee Memo Writer",
            goal="Draft a formal executive memo based on the massive amount of compiled data.",
            backstory="You write concise, Wall-Street-grade investment memos summarizing all due diligence.",
            verbose=True,
            llm=local_llm
        )

    def managing_partner(self) -> Agent:
        return Agent(
            role="Managing Partner",
            goal="Read the final memo and make a definitive YES or NO investment decision.",
            backstory="You run the VC firm. You are ruthless. You read the memo and output a final verdict of either 'YES: Take a Meeting' or 'NO: Hard Pass', followed by a one-sentence justification.",
            verbose=True,
            llm=local_llm
        )

    # --- THE TASKS ---

    def extraction_task(self) -> Task:
        return Task(description="Extract the Valuation, Ask, and Core Product from: {pitch_data}" + RULE, expected_output="Bulleted list of metrics.", agent=self.financial_parser())

    def research_task(self) -> Task:
        return Task(description="Use the Competitor Database tool on the extracted core product." + RULE, expected_output="Competition summary.", agent=self.market_researcher())

    def tech_task(self) -> Task:
        return Task(description="Use the Tech Stack Analyzer tool on the startup's tech claims." + RULE, expected_output="Tech feasibility report.", agent=self.tech_engineer())

    def social_task(self) -> Task:
        return Task(description="Use the Public Mentions tool on the startup's name." + RULE, expected_output="Public traction report.", agent=self.social_analyst())

    def risk_task(self) -> Task:
        return Task(description="Review the extracted data, competition, tech, and social reports. Identify major red flags." + RULE, expected_output="Paragraph of top risks.", agent=self.risk_assessor())

    def writing_task(self) -> Task:
        return Task(
            description="Using all previous findings, write a formal 4-paragraph investment memo." + RULE, 
            expected_output="Markdown memo detailing Financials, Market, Tech, Social, and Risks.", 
            agent=self.investment_writer(),
        )

    def decision_task(self) -> Task:
        return Task(
            description="Read the drafted memo. Decide if we should invest. Give a final YES or NO and a one-sentence reason." + RULE, 
            expected_output="A final verdict.", 
            agent=self.managing_partner(),
        )

    # --- THE FINAL ASSEMBLY ---
    def crew(self) -> Crew:
        return Crew(
            agents=[self.financial_parser(), self.market_researcher(), self.tech_engineer(), self.social_analyst(), self.risk_assessor(), self.investment_writer(), self.managing_partner()],
            tasks=[self.extraction_task(), self.research_task(), self.tech_task(), self.social_task(), self.risk_task(), self.writing_task(), self.decision_task()],
            process=Process.sequential,
            verbose=True,
        )


def run_due_diligence(pitch: str) -> tuple[str, str]:
    """Runs all seven agents. Returns the report, with its number check, and the verdict."""
    EVIDENCE.clear()
    result = VcFirmCrew().crew().kickoff(inputs={"pitch_data": pitch})
    report, verdict = result.tasks_output[-2].raw, result.tasks_output[-1].raw
    return report + warning(report, [pitch, *EVIDENCE]), verdict
