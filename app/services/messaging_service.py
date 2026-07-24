from app.agents.message_agent import MessageAgent
from app.agents.summary_agent import SummaryAgent


class MessagingService:

    def __init__(self):

        self.message_agent = MessageAgent()
        self.summary_agent = SummaryAgent()

    def generate(self, record):

        record = self.message_agent.run(record)

        record = self.summary_agent.run(record)

        return record

    def get_message(self, record):

        if not getattr(record, "generated_message", None):
            record = self.message_agent.run(record)

        return record.generated_message

    def get_summary(self, record):

        if not getattr(record, "summary", None):
            record = self.summary_agent.run(record)

        return record.summary