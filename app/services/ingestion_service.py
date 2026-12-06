from app.ingestion.csv_loader import CSVLoader
from app.ingestion.fhir_loader import FHIRClient
from app.ingestion.parser import Parser
from app.ingestion.validator import Validator
from app.ingestion.normalizer import Normalizer
from app.services.pdf_document_service import PDFDocumentService


class IngestionService:

    def __init__(self):

        self.fhir_loader = FHIRClient()
        self.parser = Parser()
        self.validator = Validator()
        self.normalizer = Normalizer()
        self.pdf_documents = PDFDocumentService()

    def load_csv(self, file_path: str):

        csv_loader = CSVLoader(file_path)

        records = csv_loader.load()


        parsed = self.parser.parse_csv(records)

        validated = self.validator.validate(parsed)

        return self.normalizer.normalize(validated)

    def load_fhir(self):

        resources = self.fhir_loader.load()

        parsed = self.parser.parse_fhir(resources)

        validated = self.validator.validate(parsed)

        return self.normalizer.normalize(validated)

    def load_pdf(
        self,
        file_path: str,
        filename: str | None = None,
        content_type: str = "application/pdf",
    ):
        return self.pdf_documents.process(
            file_path=file_path,
            filename=filename,
            content_type=content_type,
        )