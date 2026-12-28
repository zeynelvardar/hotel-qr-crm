"""
WebSocket consumer tests using channels' WebsocketCommunicator.

Requires: channels, daphne (already in requirements).
Uses InMemoryChannelLayer from settings_test.
"""

import json
import uuid

from channels.db import database_sync_to_async
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import AnonymousUser
from django.test import TransactionTestCase

from accounts.factories import StaffFactory
from chats.factories import ChatSessionFactory
from chats.models import ChatSession, Message
from chats.routing import websocket_urlpatterns
from chats.services.token_service import GuestTokenService
from hotels.factories import HotelFactory

# Test Application using real URLS.
# So consumer can read session UUIDs in URL.
application = URLRouter(websocket_urlpatterns)


class GuestChatConsumerTests(TransactionTestCase):
    """GuestChatConsumer Tests."""

    def setUp(self):
        self.hotel = HotelFactory.create()
        self.session_uuid = uuid.uuid4()
        self.token = GuestTokenService.generate_token(
            hotel_id=self.hotel.id, room_number="101"
        )

    async def _create_session(self):
        # Factory work sync, needs to wrap inside async.
        return await database_sync_to_async(ChatSessionFactory.create)(
            id=self.session_uuid,
            hotel=self.hotel,
            status=ChatSession.Status.ACTIVE,
        )

    def _communicator(self, session_uuid=None, token=None):
        session_uuid = session_uuid or self.session_uuid
        token = token or self.token
        return WebsocketCommunicator(
            application, f"/ws/chat/{session_uuid}/?token={token}"
        )

    async def test_connect_with_valid_uuid_and_token(self):
        await self._create_session()
        communicator = self._communicator()

        connected, _ = await communicator.connect()

        self.assertTrue(connected)
        await communicator.disconnect()


    async def test_connect_invalid_uuid_closes_4000(self):
        communicator = self._communicator(session_uuid="not-a-uuid")

        with self.assertRaises(ValueError):
            await communicator.connect()


    async def test_connect_invalid_token_closes_4003(self):
        await self._create_session()
        communicator = self._communicator(token="bad-token")

        connected, code = await communicator.connect()

        self.assertFalse(connected)
        self.assertEqual(code, 4003)


    async def test_send_message_creates_message(self):
        session = await self._create_session()
        communicator = self._communicator()
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        await communicator.send_to(text_data=json.dumps({
            "type": "message",
            "content": "Hello hotel",
        }))
        data = json.loads(await communicator.receive_from(timeout=5))

        self.assertEqual(data["type"], "chat_message")
        self.assertEqual(data["sender_type"], "GUEST")

        # is the message written in database ?
        exists = await database_sync_to_async(
            lambda: Message.objects.filter(
                session_id=session.id,
                content_original="Hello hotel",
            ).exists()
        )()
        self.assertTrue(exists)

        await communicator.disconnect()


    async def test_rate_limit_blocks_excessive_messages(self):
        await self._create_session()
        communicator = self._communicator()
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        # limit is 6 messages in 3 seconds. Send 8.
        for i in range(8):
            await communicator.send_to(text_data=json.dumps({
                "type": "message",
                "content": f"msg {i}",
                "temp_id": f"temp{i}"
            }))
        # during a second collect answers until nothing comes.
        responses = []
        while not await communicator.receive_nothing(timeout=1):
            responses.append(json.loads(await communicator.receive_from()))

        failed = [r for r in responses if r.get("type") == "message_failed"]
        self.assertTrue(failed)

        await communicator.disconnect()



class StaffChatConsumerTests(TransactionTestCase):
    """StaffChatConsumer Tests."""

    def setUp(self):
        self.hotel = HotelFactory.create()
        self.staff = StaffFactory.guest_relations(hotel=self.hotel)
        self.session = ChatSessionFactory.create(hotel=self.hotel)

    def _communicator(self, user):
        communicator = WebsocketCommunicator(application, "/ws/chat/staff/")
        # Manually set the user that auth middleware would normally attach.
        communicator.scope["user"] = user
        return communicator

    async def test_connect_unauthenticated_closes_4001(self):
        communicator = self._communicator(AnonymousUser())

        connected, code = await communicator.connect()

        self.assertFalse(connected)
        self.assertEqual(code, 4001)

    
    async def test_connect_authenticated_is_accepted(self):
        communicator = self._communicator(self.staff)

        connected, _ = await communicator.connect()

        self.assertTrue(connected)
        await communicator.disconnect()


    async def test_staff_message_creates_staff_message(self):
        communicator = self._communicator(self.staff)
        connected, _ = await communicator.connect()
        self.assertTrue(connected)

        await communicator.send_to(text_data=json.dumps({
            "type": "message",
            "session_uuid": str(self.session.id),
            "content": "Staff reply",
        }))
        data = json.loads(await communicator.receive_from(timeout=5))

        self.assertEqual(data["type"], "chat_message")
        self.assertEqual(data["sender_type"], "STAFF")

        exists = await database_sync_to_async(
            Message.objects.filter(
                session=self.session.id, content_original="Staff reply", sender_type="STAFF",
            ).exists
        )()
        self.assertTrue(exists)


        await communicator.disconnect()