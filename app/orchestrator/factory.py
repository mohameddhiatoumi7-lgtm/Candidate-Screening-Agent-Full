# app/orchestrator/factory.py

import yaml
import os
from typing import Dict, Any

# Import all agent classes from the app.agents module
# This is necessary so we can get the class from its name string.
from app.agents import *
from app.core.config import GOOGLE_GENAI_API_KEY

class AgentFactory:
    """
    A factory for creating and managing agents and tasks from YAML definitions.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AgentFactory, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        # Get the absolute path to the definitions directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        definitions_dir = os.path.join(os.path.dirname(base_dir), 'definitions')

        # Load agent and task definitions
        with open(os.path.join(definitions_dir, 'agents.yml'), 'r') as f:
            self.agent_configs = yaml.safe_load(f)
        
        with open(os.path.join(definitions_dir, 'tasks.yml'), 'r') as f:
            self.task_configs = yaml.safe_load(f)
            
        self.agents_cache = {}
        self._initialized = True

    def get_agent(self, agent_name: str) -> Any:
        """
        Instantiates and returns an agent based on the YAML configuration.
        Caches agent instances to avoid re-creating them.
        """
        if agent_name in self.agents_cache:
            return self.agents_cache[agent_name]

        config = self.agent_configs.get(agent_name)
        if not config:
            raise ValueError(f"Agent '{agent_name}' not found in agents.yml")

        try:
            # Find the agent class in the app.agents module
            agent_class_name = config['class']
            agent_class = getattr(agents, agent_class_name)
            
            # Instantiate the agent
            model = config.get('model', 'gemini-2.5-pro')
            agent_instance = agent_class(model=model)
            
            self.agents_cache[agent_name] = agent_instance
            return agent_instance
            
        except (AttributeError, KeyError) as e:
            raise ValueError(f"Could not create agent '{agent_name}'. Check configuration and class availability. Error: {e}")

    def run_task(self, task_name: str, **kwargs) -> Any:
        """
        Runs a task by name, using the configured agent and method.
        """
        task_config = self.task_configs.get(task_name)
        if not task_config:
            raise ValueError(f"Task '{task_name}' not found in tasks.yml")

        agent_name = task_config['agent']
        method_name = task_config['method']

        # Get the agent instance
        agent = self.get_agent(agent_name)

        # Get the method from the agent instance
        method_to_call = getattr(agent, method_name)

        # Call the method with the provided arguments
        return method_to_call(**kwargs)

# Create a singleton instance of the factory for the app to use
agent_factory = AgentFactory()
