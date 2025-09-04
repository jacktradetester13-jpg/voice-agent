from langgraph.graph import StateGraph, START, END
from ..agents import VoiceAgent
from ..state import VoiceAgentState

class ConversationalAIWorkflow:
  def setup_node(self, workflow: StateGraph):
    workflow.add_node("prepare_wav", VoiceAgent.raw_pcm_to_wav_bytesio)
    workflow.add_node("transcribe", VoiceAgent.listen)
    workflow.add_node("generate_response", VoiceAgent.process_audio)
    # workflow.add_node("synthesize_speech", VoiceAgent.respond)

  def setup_edge(self, workflow: StateGraph):
    workflow.add_edge(START, "prepare_wav")
    workflow.add_edge("prepare_wav", "transcribe")
    workflow.add_edge("transcribe", "generate_response")
    workflow.add_edge("generate_response", END)
    # workflow.add_edge("synthesize_speech", END)

  def init_graph(self) -> StateGraph:
    workflow = StateGraph(VoiceAgentState)

    self.setup_node(workflow)
    self.setup_edge(workflow)

    return workflow.compile()
  