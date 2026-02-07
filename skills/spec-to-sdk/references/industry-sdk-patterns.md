# Industry SDK Patterns

## Google A2A (Agent-to-Agent) Protocol Patterns

### Agent Card Pattern
Google A2A uses an "Agent Card" similar to P3394 manifests:

```python
from pydantic import BaseModel, HttpUrl
from typing import List, Optional

class AgentSkill(BaseModel):
    """Skill/capability declaration (A2A pattern)."""
    id: str
    name: str
    description: str
    tags: List[str] = []
    examples: List[str] = []  # Example prompts

class AgentProvider(BaseModel):
    """Provider/organization info."""
    organization: str
    url: Optional[HttpUrl] = None

class AgentCard(BaseModel):
    """Agent Card - the public identity of an agent.

    Similar to P3394 Agent Manifest but follows A2A conventions.
    """
    name: str
    description: str
    url: HttpUrl
    provider: AgentProvider
    version: str
    skills: List[AgentSkill] = []

    # A2A-specific
    documentationUrl: Optional[HttpUrl] = None
    logoUrl: Optional[HttpUrl] = None
```

### Task/Artifact Pattern
A2A uses Task objects with Artifacts for multi-step workflows:

```python
from enum import Enum
from typing import Any, Dict, List, Optional

class TaskState(str, Enum):
    """A2A task states."""
    SUBMITTED = "submitted"
    WORKING = "working"
    INPUT_REQUIRED = "input-required"
    COMPLETED = "completed"
    CANCELED = "canceled"
    FAILED = "failed"

class Artifact(BaseModel):
    """Output artifact from task execution."""
    name: str
    description: Optional[str] = None
    parts: List[Dict[str, Any]]  # Content parts
    index: int = 0

class Task(BaseModel):
    """A2A Task - unit of work between agents."""
    id: str
    sessionId: str
    status: TaskState
    artifacts: List[Artifact] = []
    history: List["Message"] = []
```

### Message Parts Pattern
A2A uses multi-part messages (text, data, file):

```python
class TextPart(BaseModel):
    type: str = "text"
    text: str

class DataPart(BaseModel):
    type: str = "data"
    data: Dict[str, Any]

class FilePart(BaseModel):
    type: str = "file"
    file: FileContent

class Message(BaseModel):
    """Multi-part message (A2A pattern)."""
    role: str  # "user" or "agent"
    parts: List[Union[TextPart, DataPart, FilePart]]
```

## Microsoft Bot Framework SDK (BotBuilder) Patterns

The BotBuilder SDK for Python provides proven patterns for conversational AI.

### Activity & Turn Context Pattern
BotBuilder uses Activity objects and TurnContext for message handling:

```python
from enum import Enum
from typing import Any, Callable, List, Optional
from datetime import datetime

class ActivityTypes(str, Enum):
    """Types of activities in Bot Framework."""
    MESSAGE = "message"
    CONTACT_RELATION_UPDATE = "contactRelationUpdate"
    CONVERSATION_UPDATE = "conversationUpdate"
    TYPING = "typing"
    END_OF_CONVERSATION = "endOfConversation"
    EVENT = "event"
    INVOKE = "invoke"

class ChannelAccount(BaseModel):
    """Represents a user or bot account on a channel."""
    id: str
    name: Optional[str] = None
    aad_object_id: Optional[str] = None
    role: Optional[str] = None

class ConversationAccount(BaseModel):
    """Represents a conversation."""
    id: str
    name: Optional[str] = None
    conversation_type: Optional[str] = None
    is_group: bool = False
    tenant_id: Optional[str] = None

class Activity(BaseModel):
    """Core message/event object in Bot Framework.

    Maps to P3394 UMFMessage but follows BotBuilder conventions.
    """
    type: ActivityTypes
    id: Optional[str] = None
    timestamp: Optional[datetime] = None
    channel_id: str
    from_property: ChannelAccount = Field(alias="from")
    conversation: ConversationAccount
    recipient: ChannelAccount
    text: Optional[str] = None
    value: Optional[Any] = None
    attachments: List["Attachment"] = []
    entities: List[Any] = []
    reply_to_id: Optional[str] = None
    service_url: Optional[str] = None

    class Config:
        populate_by_name = True
```

### TurnContext Pattern
Wraps activity with helper methods for responding:

```python
class TurnContext:
    """Context for a single turn of conversation.

    Provides methods to respond, send activities, and access state.
    """

    def __init__(self, adapter: "BotAdapter", activity: Activity):
        self.adapter = adapter
        self.activity = activity
        self._responded = False
        self._on_send_activities: List[Callable] = []
        self._on_delete_activity: List[Callable] = []
        self._on_update_activity: List[Callable] = []

    @property
    def responded(self) -> bool:
        return self._responded

    async def send_activity(self, activity_or_text: Union[Activity, str]) -> None:
        """Send an activity back to the user."""
        if isinstance(activity_or_text, str):
            activity = Activity(
                type=ActivityTypes.MESSAGE,
                text=activity_or_text,
                channel_id=self.activity.channel_id,
                conversation=self.activity.conversation,
                from_property=self.activity.recipient,
                recipient=self.activity.from_property,
            )
        else:
            activity = activity_or_text

        await self.adapter.send_activities(self, [activity])
        self._responded = True

    async def send_activities(self, activities: List[Activity]) -> None:
        """Send multiple activities."""
        await self.adapter.send_activities(self, activities)
        self._responded = True
```

### ActivityHandler Pattern
Base class for handling different activity types:

```python
class ActivityHandler:
    """Base handler for bot activities (BotBuilder pattern).

    Subclass and override on_* methods to handle specific activities.
    """

    async def on_turn(self, turn_context: TurnContext) -> None:
        """Main entry point - routes to specific handlers."""
        if turn_context.activity.type == ActivityTypes.MESSAGE:
            await self.on_message_activity(turn_context)
        elif turn_context.activity.type == ActivityTypes.CONVERSATION_UPDATE:
            await self.on_conversation_update_activity(turn_context)
        elif turn_context.activity.type == ActivityTypes.EVENT:
            await self.on_event_activity(turn_context)
        # ... other activity types

    async def on_message_activity(self, turn_context: TurnContext) -> None:
        """Handle incoming messages. Override in subclass."""
        pass

    async def on_conversation_update_activity(
        self, turn_context: TurnContext
    ) -> None:
        """Handle conversation updates (members added/removed)."""
        if turn_context.activity.members_added:
            await self.on_members_added_activity(
                turn_context.activity.members_added, turn_context
            )

    async def on_members_added_activity(
        self, members_added: List[ChannelAccount], turn_context: TurnContext
    ) -> None:
        """Handle new members joining. Override for welcome messages."""
        pass

    async def on_event_activity(self, turn_context: TurnContext) -> None:
        """Handle event activities."""
        pass
```

### Adapter Pattern
Adapters connect to specific channels:

```python
from abc import ABC, abstractmethod

class BotAdapter(ABC):
    """Base adapter for connecting to channels (BotBuilder pattern)."""

    def __init__(self):
        self._middleware: List["Middleware"] = []

    def use(self, middleware: "Middleware") -> "BotAdapter":
        """Add middleware to the adapter pipeline."""
        self._middleware.append(middleware)
        return self

    @abstractmethod
    async def send_activities(
        self, context: TurnContext, activities: List[Activity]
    ) -> None:
        """Send activities to the channel."""
        ...

    @abstractmethod
    async def process_activity(
        self,
        activity: Activity,
        logic: Callable[[TurnContext], Awaitable[None]],
    ) -> None:
        """Process an incoming activity through the middleware pipeline."""
        ...


class ConsoleAdapter(BotAdapter):
    """Adapter for console/CLI testing."""

    async def send_activities(
        self, context: TurnContext, activities: List[Activity]
    ) -> None:
        for activity in activities:
            print(f"Bot: {activity.text}")

    async def process_activity(
        self, activity: Activity, logic: Callable
    ) -> None:
        context = TurnContext(self, activity)
        await logic(context)
```

### State Management Pattern
BotBuilder uses state accessors for persistence:

```python
class BotState(ABC):
    """Base class for bot state management."""

    def __init__(self, storage: "Storage"):
        self._storage = storage
        self._keys: Dict[str, str] = {}

    def create_property(self, name: str) -> "StatePropertyAccessor":
        """Create a property accessor for this state."""
        return StatePropertyAccessor(self, name)

    @abstractmethod
    def get_storage_key(self, turn_context: TurnContext) -> str:
        """Get the storage key for this context."""
        ...

    async def load(self, turn_context: TurnContext) -> Dict[str, Any]:
        """Load state from storage."""
        key = self.get_storage_key(turn_context)
        items = await self._storage.read([key])
        return items.get(key, {})

    async def save_changes(self, turn_context: TurnContext) -> None:
        """Save state changes to storage."""
        ...


class ConversationState(BotState):
    """State scoped to a conversation."""

    def get_storage_key(self, turn_context: TurnContext) -> str:
        return f"conversation/{turn_context.activity.conversation.id}"


class UserState(BotState):
    """State scoped to a user."""

    def get_storage_key(self, turn_context: TurnContext) -> str:
        return f"user/{turn_context.activity.from_property.id}"
```

### Dialog Pattern
Multi-turn conversation flows:

```python
class Dialog(ABC):
    """Base dialog for multi-turn conversations."""

    def __init__(self, dialog_id: str):
        self.id = dialog_id

    @abstractmethod
    async def begin_dialog(
        self, dc: "DialogContext", options: Any = None
    ) -> "DialogTurnResult":
        """Start the dialog."""
        ...

    @abstractmethod
    async def continue_dialog(self, dc: "DialogContext") -> "DialogTurnResult":
        """Continue the dialog."""
        ...


class WaterfallDialog(Dialog):
    """Sequential step-based dialog (BotBuilder pattern)."""

    def __init__(self, dialog_id: str, steps: List[Callable]):
        super().__init__(dialog_id)
        self._steps = steps

    async def begin_dialog(self, dc: "DialogContext", options=None):
        """Start at first step."""
        dc.active_dialog = {"id": self.id, "step": 0, "values": options or {}}
        return await self._run_step(dc, 0)

    async def continue_dialog(self, dc: "DialogContext"):
        """Continue to next step."""
        step = dc.active_dialog["step"]
        return await self._run_step(dc, step)

    async def _run_step(self, dc, step_index):
        if step_index >= len(self._steps):
            return DialogTurnResult(status=DialogTurnStatus.COMPLETE)

        step_context = WaterfallStepContext(dc, step_index)
        result = await self._steps[step_index](step_context)
        dc.active_dialog["step"] = step_index + 1
        return result
```

## Combined P3394 SDK Patterns

### Unified Agent Interface

```python
class P3394Agent:
    """P3394 Agent combining A2A and MS patterns."""

    def __init__(
        self,
        manifest: AgentManifest,
        adapter: ChannelAdapter,
        session_manager: SessionManager,
    ):
        self.manifest = manifest
        self.adapter = adapter
        self.session_manager = session_manager
        self._tools: Dict[str, Tool] = {}

    # Builder pattern for configuration
    @classmethod
    def builder(cls, agent_uri: str) -> "AgentBuilder":
        return AgentBuilder(agent_uri)

    # A2A-style task handling
    async def submit_task(self, task: Task) -> Task:
        """Submit a task for processing."""
        ...

    async def get_task(self, task_id: str) -> Task:
        """Get task status and artifacts."""
        ...

    # MS-style thread/run handling
    async def create_thread(self) -> Thread:
        """Create a new conversation thread."""
        session = await self.session_manager.create_session()
        return Thread(id=session.session_id, created_at=datetime.utcnow())

    async def create_run(self, thread_id: str, message: UMFMessage) -> Run:
        """Create a run within a thread."""
        ...

    # Tool registration
    def register_tool(self, tool: Tool) -> None:
        """Register a tool/capability."""
        self._tools[tool.name] = tool

    # P3394 native messaging
    async def send(self, message: UMFMessage) -> None:
        """Send UMF message."""
        await self.adapter.send(message)

    async def receive(self) -> UMFMessage:
        """Receive UMF message."""
        return await self.adapter.receive()
```

### Client SDK Pattern

```python
class P3394Client:
    """Client for interacting with P3394 agents."""

    def __init__(self, base_url: str, auth: Optional[AuthConfig] = None):
        self.base_url = base_url
        self.auth = auth
        self._session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self) -> "P3394Client":
        self._session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, *args):
        if self._session:
            await self._session.close()

    # Discovery
    async def get_agent_card(self, agent_url: str) -> AgentCard:
        """Fetch agent's public card/manifest."""
        ...

    # Task operations (A2A style)
    async def send_task(self, task: Task) -> Task:
        """Send task to agent."""
        ...

    async def get_task_status(self, task_id: str) -> Task:
        """Poll task status."""
        ...

    # Streaming support
    async def stream_task(self, task: Task) -> AsyncIterator[TaskUpdate]:
        """Stream task updates via SSE."""
        ...
```

## SDK Organization Following Industry Standards

```
p3394_sdk/
├── p3394/
│   ├── __init__.py
│   ├── client.py           # P3394Client (high-level API)
│   ├── agent.py            # P3394Agent base class
│   ├── builder.py          # AgentBuilder (fluent API)
│   ├── core/
│   │   ├── models.py       # UMF, Envelope, Payload
│   │   ├── manifest.py     # AgentManifest, AgentCard
│   │   ├── task.py         # Task, Artifact (A2A style)
│   │   ├── thread.py       # Thread, Run (MS style)
│   │   └── tools.py        # Tool definitions
│   ├── adapters/           # Protocol adapters
│   ├── channels/           # Channel implementations
│   └── utils/
│       ├── streaming.py    # SSE/streaming utilities
│       └── auth.py         # Authentication helpers
└── tests/
```
