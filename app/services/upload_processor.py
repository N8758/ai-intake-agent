from app.database.connection import SessionLocal
from app.services.job_manager import JobManager
from app.services.pipeline_service import PipelineService
from app.services.ingestion_service import IngestionService


class UploadProcessor:

    @staticmethod
    def process_csv_job(job_id: str, csv_path: str):
         



        print("\n========== BACKGROUND JOB STARTED ==========")
        print("Job ID:", job_id)
        print("CSV Path:", csv_path)




        db = SessionLocal()

        try:

            ingestion = IngestionService()
            records = ingestion.load_csv(csv_path)

            print("Records Loaded:", len(records))

            pipeline = PipelineService(db)

            total = len(records)

            job = JobManager.get_job(job_id)

            if job:
                job["total_records"] = total

            for index, record in enumerate(records, start=1):


                print(f"Processing Record {index}")

                try:

                    pipeline.process_record(record)

                    JobManager.update_progress(job_id)

                except Exception as exc:


                     if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):

                         job["status"] = "FAILED"
                         job["message"] = "AI API quota is over. Please try again tomorrow."
                         return

                     print(f"Record {index} failed: {exc}")
                     continue

            job = JobManager.get_job(job_id)

            if job:
                job["status"] = "COMPLETED"
                job["progress"] = 100
                job["processed_records"] = total
                job["message"] = "CSV processed successfully."

        except Exception as exc:

            print("\n========== BACKGROUND JOB ERROR ==========")
            print(str(exc))

            JobManager.fail_job(
                job_id,
                str(exc)
            )

        finally:

            db.close()