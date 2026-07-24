import httpx

from app.crm.serializer import CRMSerializer
from app.utils.logger import Logger
from app.utils.exceptions import CRMException


logger = Logger.get_logger(__name__)


class CRMSender:

    def __init__(
        self,
        endpoint: str,
        timeout: int = 30,
    ):

        self.endpoint = endpoint
        self.timeout = timeout

    def send(self, record):

        payload = CRMSerializer.serialize(record)

        try:

            with httpx.Client(timeout=self.timeout) as client:

                response = client.post(
                    self.endpoint,
                    json=payload,
                )

                response.raise_for_status()

            logger.info(
                "CRM payload sent successfully. Record ID: %s",
                getattr(record, "id", None),
            )

            return {
                "success": True,
                "status_code": response.status_code,
                "payload": payload,
                "response": response.json() if response.content else {},
            }

        except Exception as exc:

            logger.exception(
                "Failed to send CRM payload."
            )

            raise CRMException(str(exc)) from exc

    def send_many(self, records):

        results = []

        for record in records:

            try:
                results.append(self.send(record))

            except Exception as exc:

                results.append(
                    {
                        "success": False,
                        "record_id": getattr(record, "id", None),
                        "error": str(exc),
                    }
                )

        return results