"""CLI tool for x402Nano Agent management"""

import sys
import subprocess
import shutil
import requests
from pathlib import Path
from typing import Optional


def check_docker():
    """Check if Docker is installed and running"""
    if not shutil.which("docker"):
        print("❌ Docker is not installed!")
        print("   Install from: https://www.docker.com/products/docker-desktop")
        return False
    
    # Check if Docker is running
    try:
        subprocess.run(
            ["docker", "ps"],
            check=True,
            capture_output=True
        )
        return True
    except subprocess.CalledProcessError:
        print("❌ Docker is not running!")
        print("   Start Docker Desktop and try again")
        return False


def install_agent():
    """Install x402Nano-Agent"""
    print("📦 Installing x402Nano-Agent...")
    
    # Check if already installed
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if agent_dir.exists():
        print(f"✅ Agent already installed at {agent_dir}")
        return True
    
    # Create directory
    agent_dir.parent.mkdir(parents=True, exist_ok=True)
    
    # Clone repository
    print("   Cloning x402Nano-Agent repository...")
    try:
        subprocess.run(
            ["git", "clone", 
             "https://github.com/x402nano-com/x402Nano-Agent.git",
             str(agent_dir)],
            check=True
        )
        print(f"✅ Agent installed at {agent_dir}")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to clone repository")
        print("   Make sure git is installed: https://git-scm.com/downloads")
        return False


def start_agent():
    """Start x402Nano-Agent with Docker"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if not agent_dir.exists():
        print("❌ Agent not installed! Run: x402nano-agent setup")
        return False
    
    # Check for updates before starting
    print("🔍 Checking for updates...")
    
    # Check SDK
    from . import __version__
    latest_sdk = check_sdk_updates()
    if latest_sdk:
        print(f"⚠️  SDK update available: v{__version__} → v{latest_sdk}")
        print("   Update with: x402nano-agent update")
    
    # Check Agent
    if check_agent_updates():
        print(f"⚠️  Agent update available")
        print("   Update with: x402nano-agent update")
    
    if latest_sdk or check_agent_updates():
        print()
    
    print("🚀 Starting x402Nano-Agent...")
    print("   Building Docker image (this may take a few minutes)...")
    
    try:
        # Build and start with docker-compose
        subprocess.run(
            ["docker-compose", "up", "-d", "--build"],
            cwd=agent_dir,
            check=True
        )
        print("✅ Agent started on http://127.0.0.1:7860")
        print("   View logs: x402nano-agent logs")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to start agent")
        return False


def stop_agent():
    """Stop x402Nano-Agent"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if not agent_dir.exists():
        print("❌ Agent not installed!")
        return False
    
    print("🛑 Stopping x402Nano-Agent...")
    
    try:
        subprocess.run(
            ["docker-compose", "down"],
            cwd=agent_dir,
            check=True
        )
        print("✅ Agent stopped")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to stop agent")
        return False


def show_logs():
    """Show agent logs"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if not agent_dir.exists():
        print("❌ Agent not installed!")
        return False
    
    try:
        subprocess.run(
            ["docker-compose", "logs", "-f", "--tail", "50"],
            cwd=agent_dir
        )
    except KeyboardInterrupt:
        pass


def check_sdk_updates() -> Optional[str]:
    """Check if SDK update is available"""
    try:
        from . import __version__
        response = requests.get(
            "https://pypi.org/pypi/x402nano-agent-sdk/json",
            timeout=3
        )
        latest = response.json()['info']['version']
        if latest != __version__:
            return latest
    except:
        pass
    return None


def check_agent_updates() -> bool:
    """Check if Agent updates are available"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if not agent_dir.exists():
        return False
    
    try:
        # Fetch latest from remote
        subprocess.run(
            ["git", "fetch"],
            cwd=agent_dir,
            capture_output=True,
            check=True
        )
        
        # Check if behind
        result = subprocess.run(
            ["git", "rev-list", "HEAD..origin/main", "--count"],
            cwd=agent_dir,
            capture_output=True,
            text=True,
            check=True
        )
        
        behind = int(result.stdout.strip())
        return behind > 0
    except:
        return False


def update_sdk():
    """Update SDK to latest version"""
    print("📦 Updating x402Nano Agent SDK...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "x402nano-agent-sdk"],
            check=True
        )
        print("✅ SDK updated successfully")
        print("   Restart your Python application to use the new version")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to update SDK")
        return False


def update_agent():
    """Update x402Nano-Agent to latest version"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    if not agent_dir.exists():
        print("❌ Agent not installed! Run: x402nano-agent setup")
        return False
    
    print("📦 Updating x402Nano-Agent...")
    
    # Check if agent is running
    try:
        result = subprocess.run(
            ["docker-compose", "ps", "--services", "--filter", "status=running"],
            cwd=agent_dir,
            capture_output=True,
            text=True
        )
        was_running = bool(result.stdout.strip())
    except:
        was_running = False
    
    # Stop if running
    if was_running:
        print("   Stopping agent...")
        subprocess.run(["docker-compose", "down"], cwd=agent_dir, check=True)
    
    # Pull latest code
    print("   Fetching latest version...")
    try:
        subprocess.run(
            ["git", "pull", "origin", "main"],
            cwd=agent_dir,
            check=True
        )
    except subprocess.CalledProcessError:
        print("❌ Failed to update agent")
        return False
    
    # Rebuild and restart
    print("   Rebuilding Docker image...")
    try:
        subprocess.run(
            ["docker-compose", "build", "--pull"],
            cwd=agent_dir,
            check=True
        )
        
        if was_running:
            print("   Restarting agent...")
            subprocess.run(
                ["docker-compose", "up", "-d"],
                cwd=agent_dir,
                check=True
            )
            print("✅ Agent updated and restarted")
        else:
            print("✅ Agent updated")
            print("   Start with: x402nano-agent start")
        
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to rebuild agent")
        return False


def update_all():
    """Update both SDK and Agent"""
    print("🔄 Checking for updates...")
    print("=" * 40)
    
    # Check SDK updates
    from . import __version__
    print(f"\n📦 SDK version: {__version__}")
    latest_sdk = check_sdk_updates()
    if latest_sdk:
        print(f"   ⚠️  Update available: {latest_sdk}")
        sdk_needs_update = True
    else:
        print("   ✅ Up to date")
        sdk_needs_update = False
    
    # Check Agent updates
    print(f"\n🤖 Agent:")
    agent_needs_update = check_agent_updates()
    if agent_needs_update:
        print("   ⚠️  Update available")
    else:
        print("   ✅ Up to date")
    
    # Perform updates if needed
    if sdk_needs_update or agent_needs_update:
        print("\n" + "=" * 40)
        response = input("\nUpdate now? [Y/n]: ").strip().lower()
        
        if response in ['', 'y', 'yes']:
            print()
            if sdk_needs_update:
                update_sdk()
            if agent_needs_update:
                print()
                update_agent()
        else:
            print("Update cancelled")
    else:
        print("\n✅ Everything is up to date!")


def show_status():
    """Show agent status"""
    agent_dir = Path.home() / ".x402nano" / "agent"
    
    print("x402Nano Agent Status")
    print("=" * 40)
    
    if not agent_dir.exists():
        print("❌ Agent not installed")
        print("   Run: x402nano-agent setup")
        return
    
    print(f"✅ Agent installed at {agent_dir}")
    
    # Check if running
    try:
        result = subprocess.run(
            ["docker-compose", "ps", "--services", "--filter", "status=running"],
            cwd=agent_dir,
            capture_output=True,
            text=True
        )
        
        if result.stdout.strip():
            print("✅ Agent is running")
            print(f"   URL: http://127.0.0.1:7860")
        else:
            print("⚠️  Agent is not running")
            print("   Start: x402nano-agent start")
    except subprocess.CalledProcessError:
        print("❌ Could not check status")


def setup():
    """Complete setup: check dependencies + install + start"""
    print("🔧 x402Nano Agent Setup")
    print("=" * 40)
    
    # Check Docker
    if not check_docker():
        return False
    
    # Install agent
    if not install_agent():
        return False
    
    # Start agent (includes update check)
    if not start_agent():
        return False
    
    print("\n" + "=" * 40)
    print("✅ Setup complete!")
    print("\nNext steps:")
    print("1. Create a wallet in the agent")
    print("2. Use the SDK in your Python code:")
    print("\n   from x402nano_agent_sdk import Agent")
    print('   agent = Agent(agent_url="http://127.0.0.1:7860")')
    print("   # ... use agent.pay(), agent.request_payment(), etc.")
    print("\nUseful commands:")
    print("  x402nano-agent status   # Check if running")
    print("  x402nano-agent logs     # View logs")
    print("  x402nano-agent update   # Update SDK and Agent")
    print("  x402nano-agent stop     # Stop agent")


def main():
    """Main CLI entry point"""
    if len(sys.argv) < 2:
        print("x402Nano Agent CLI")
        print("\nUsage:")
        print("  x402nano-agent setup     # Complete setup (install + start)")
        print("  x402nano-agent install   # Install agent only")
        print("  x402nano-agent start     # Start agent")
        print("  x402nano-agent stop      # Stop agent")
        print("  x402nano-agent status    # Show status")
        print("  x402nano-agent logs      # Show logs")
        print("  x402nano-agent update    # Update SDK and Agent")
        return
    
    command = sys.argv[1]
    
    if command == "setup":
        setup()
    elif command == "install":
        if check_docker():
            install_agent()
    elif command == "start":
        if check_docker():
            start_agent()
    elif command == "stop":
        stop_agent()
    elif command == "status":
        show_status()
    elif command == "logs":
        show_logs()
    elif command == "update":
        update_all()
    else:
        print(f"Unknown command: {command}")
        print("Run 'x402nano-agent' for help")


if __name__ == "__main__":
    main()
