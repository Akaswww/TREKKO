
import asyncio
import logging

from sqlalchemy import select

from starlette.concurrency import run_in_threadpool

from app.database.connection import SessionLocal

from app.database.models import SafetyAlert

from app.api.routes.live import get_service

from app.core.serialization import make_serializable

from app.realtime.connection_manager import manager


logger = logging.getLogger(__name__)


class SafetyMonitor:

    def __init__(self, interval_s=30):

        self.interval_s = interval_s

    def evaluate_session(self):

        service = get_service()

        session_id = service.provider.session_id

        observations = service.get_trekkers()

        events = []

        with SessionLocal() as db:

            for trekker in observations["trekkers"]:

                trekker_id = trekker["trekker_id"]

                try:

                    result = service.get_safety(
                        trekker_id
                    )

                    decision = result["safety_decision"]

                    if decision["priority"] not in {
                        "MEDIUM",
                        "HIGH",
                        "CRITICAL"
                    }:
                        continue

                    for reason in decision["reasons"]:

                        existing = db.scalar(
                            select(SafetyAlert).where(
                                SafetyAlert.session_id
                                == session_id,

                                SafetyAlert.device_id
                                == trekker_id,

                                SafetyAlert.alert_type
                                == reason,

                                SafetyAlert.status
                                == "OPEN"
                            )
                        )

                        details = make_serializable(
                            result
                        )

                        if existing is not None:

                            ranks = {
                                "LOW": 1,
                                "MEDIUM": 2,
                                "HIGH": 3,
                                "CRITICAL": 4
                            }

                            if ranks.get(
                                decision["priority"], 0
                            ) <= ranks.get(
                                existing.priority, 0
                            ):
                                continue

                            alert = existing

                            alert.priority = (
                                decision["priority"]
                            )

                            alert.details = details

                            event_type = "SAFETY_ALERT_UPDATED"

                        else:

                            alert = SafetyAlert(
                                session_id=session_id,
                                device_id=trekker_id,
                                alert_type=reason,
                                priority=decision["priority"],
                                message=decision["action"],
                                details=details,
                                status="OPEN"
                            )

                            db.add(alert)

                            event_type = "SAFETY_ALERT"

                        alert.message = decision["action"]

                        db.flush()

                        event = {
                            "event": event_type,
                            "session_id": session_id,
                            "alert_id": alert.id,
                            "device_id": trekker_id,
                            "alert_type": reason,
                            "priority": alert.priority,
                            "message": alert.message,
                            "status": alert.status,
                            "data_source": result["data_source"]
                        }

                        db.commit()

                        events.append(event)

                        logger.warning(
                            "%s | %s | %s",
                            trekker_id,
                            reason,
                            alert.priority
                        )

                except Exception:

                    db.rollback()

                    logger.exception(
                        "Safety evaluation failed for %s",
                        trekker_id
                    )

        return events

    async def run(self):

        logger.info("TREKKO Safety Monitor started")

        while True:

            try:

                events = await run_in_threadpool(
                    self.evaluate_session
                )

                for event in events:

                    await manager.broadcast(
                        event["session_id"],
                        event
                    )

            except asyncio.CancelledError:

                raise

            except Exception:

                logger.exception(
                    "Safety monitoring cycle failed"
                )

            await asyncio.sleep(
                self.interval_s
            )


safety_monitor = SafetyMonitor(interval_s=30)
