import logging
from typing import Any

import firebase_admin
from firebase_admin import firestore

from match_the_reel_mcp.config import settings

logger = logging.getLogger(__name__)


def initialize_firebase() -> firebase_admin.App:
    """
    Initialise the Firebase Admin SDK.
    Supports Application Default Credentials (ADC) or explicit project ID.
    """
    try:
        # Check if already initialised
        return firebase_admin.get_app()
    except ValueError:
        logger.info(
            "Initialising Firebase Admin SDK for project: %s",
            settings.FIREBASE_PROJECT_ID,
        )

        # In Cloud Run, this will automatically use the service account's
        # identity (ADC).
        # Locally, it will use GOOGLE_APPLICATION_CREDENTIALS if set.
        app = firebase_admin.initialize_app(
            options={"projectId": settings.FIREBASE_PROJECT_ID}
        )
        return app


def get_firestore_client() -> Any:
    """
    Return a Firestore client instance.
    """
    initialize_firebase()
    return firestore.client()
