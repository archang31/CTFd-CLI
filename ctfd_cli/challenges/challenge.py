from ..utils.logger import logger
from ..utils.handler import RequestHandler, Mode
from ..ctfd import CTFd

from typing import Dict
import json


class ChallengeHandler:

    def __init__(self, ctfd: CTFd):
        self.ctfd = ctfd

    def __request__(self, req, default_ret_val=None, default_status_code=200):
        if req.status_code != default_status_code and req.status_code != 200:
            logger.error(f"Bad status code: {req.status_code}, Response: {req.text[:500]}")
            return default_ret_val
        try:
            json_data = req.json()
            data = json_data.get('data', json_data)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response status: {req.status_code}")
            logger.error(f"Response text: {req.text[:500]}")
            return default_ret_val
        except KeyError:
            logger.error(f"An error occurred when parsing response: {json_data}")
            return default_ret_val
        return data

    def create_challenge(self, challenge_data: Dict) -> Dict:
        """
        Create a challenge in CTFd

        Args:
            challenge_data: Dictionary containing challenge data matching CTFd API format

        Returns:
            Created challenge data or None on failure
        """
        logger.info(f"Creating challenge: {challenge_data.get('name', 'Unknown')}")

        r = RequestHandler.MakeRequest(
            mode=Mode.POST,
            url=f"{self.ctfd.ctfd_instance}/api/v1/challenges",
            token=self.ctfd.ctfd_token,
            json=challenge_data
        )

        data = self.__request__(r, None, 200)
        if data is None:
            logger.error(f"Failed to create challenge. Status: {r.status_code}, Response: {r.text}")
            return None

        logger.info(f"Successfully created challenge with ID: {data.get('id', 'Unknown')}")
        return data

    def create_challenge_from_file(self, file_path: str) -> Dict:
        """
        Create a challenge from a JSON file (post.data format)

        Args:
            file_path: Path to JSON file containing challenge data

        Returns:
            Created challenge data or None on failure
        """
        try:
            with open(file_path, 'r') as f:
                challenge_data = json.load(f)
        except FileNotFoundError:
            logger.error(f"File {file_path} not found")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in file {file_path}: {e}")
            return None

        return self.create_challenge(challenge_data)

    def get_challenge_by_id(self, id: int) -> Dict:
        """
        Get a challenge by ID

        Args:
            id: Challenge ID

        Returns:
            Challenge data or None on failure
        """
        logger.info(f"Getting challenge {id}")

        r = RequestHandler.MakeRequest(
            mode=Mode.GET,
            url=f"{self.ctfd.ctfd_instance}/api/v1/challenges/{id}",
            token=self.ctfd.ctfd_token
        )

        data = self.__request__(r, None)
        if data is None:
            logger.error(f"Failed to get challenge {id}")
            return None

        return data

    def get_all_challenges(self) -> list:
        """
        Get all challenges

        Returns:
            List of challenges or empty list on failure
        """
        logger.info("Getting all challenges")

        r = RequestHandler.MakeRequest(
            mode=Mode.GET,
            url=f"{self.ctfd.ctfd_instance}/api/v1/challenges",
            token=self.ctfd.ctfd_token
        )

        data = self.__request__(r, [])
        if data == []:
            logger.error("Failed to get challenges")
            return []

        return data

    def update_challenge(self, id: int, challenge_data: Dict) -> Dict:
        """
        Update a challenge

        Args:
            id: Challenge ID
            challenge_data: Dictionary containing updated challenge data

        Returns:
            Updated challenge data or None on failure
        """
        logger.info(f"Updating challenge {id}")

        r = RequestHandler.MakeRequest(
            mode=Mode.PATCH,
            url=f"{self.ctfd.ctfd_instance}/api/v1/challenges/{id}",
            token=self.ctfd.ctfd_token,
            json=challenge_data
        )

        data = self.__request__(r, None)
        if data is None:
            logger.error(f"Failed to update challenge {id}")
            return None

        logger.info(f"Successfully updated challenge {id}")
        return data

    def delete_challenge(self, id: int) -> bool:
        """
        Delete a challenge

        Args:
            id: Challenge ID

        Returns:
            True on success, False on failure
        """
        logger.info(f"Deleting challenge {id}")

        r = RequestHandler.MakeRequest(
            mode=Mode.DELETE,
            url=f"{self.ctfd.ctfd_instance}/api/v1/challenges/{id}",
            token=self.ctfd.ctfd_token
        )

        if r.status_code == 200:
            logger.info(f"Successfully deleted challenge {id}")
            return True

        logger.error(f"Failed to delete challenge {id}. Status: {r.status_code}")
        return False

    def create_hint(self, hint_data: Dict) -> Dict:
        """
        Create a hint for a challenge

        Args:
            hint_data: Dictionary containing hint data with challenge_id, content, cost

        Returns:
            Created hint data or None on failure
        """
        challenge_id = hint_data.get('challenge_id')
        logger.info(f"Creating hint for challenge {challenge_id}")

        r = RequestHandler.MakeRequest(
            mode=Mode.POST,
            url=f"{self.ctfd.ctfd_instance}/api/v1/hints",
            token=self.ctfd.ctfd_token,
            json=hint_data
        )

        data = self.__request__(r, None, 200)
        if data is None:
            logger.error(f"Failed to create hint. Status: {r.status_code}, Response: {r.text}")
            return None

        logger.info(f"Successfully created hint with ID: {data.get('id', 'Unknown')}")
        return data

    def create_hint_from_file(self, file_path: str, challenge_id: int = None) -> Dict:
        """
        Create a hint from a JSON file (hint.data format)

        Args:
            file_path: Path to JSON file containing hint data
            challenge_id: Override challenge_id from file (optional)

        Returns:
            Created hint data or None on failure
        """
        try:
            with open(file_path, 'r') as f:
                hint_data = json.load(f)
        except FileNotFoundError:
            logger.error(f"File {file_path} not found")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in file {file_path}: {e}")
            return None

        # Override challenge_id if provided
        if challenge_id is not None:
            hint_data['challenge_id'] = challenge_id

        # Validate required fields
        if hint_data.get('challenge_id') is None:
            logger.error(f"challenge_id is required in hint data")
            return None

        return self.create_hint(hint_data)
