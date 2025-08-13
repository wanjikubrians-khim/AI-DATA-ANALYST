#!/usr/bin/env python3
"""
Development setup script for AI Data Analyst project
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
import venv
import platform


class DevSetup:
    """Development environment setup and management"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.venv_path = self.project_root / "venv"
        self.is_windows = platform.system() == "Windows"
        
    def create_virtual_env(self):
        """Create Python virtual environment"""
        print("Creating virtual environment...")
        
        if self.venv_path.exists():
            print(f"Virtual environment already exists at {self.venv_path}")
            return
        
        venv.create(self.venv_path, with_pip=True)
        print(f"Virtual environment created at {self.venv_path}")
    
    def get_pip_path(self):
        """Get path to pip executable in virtual environment"""
        if self.is_windows:
            return self.venv_path / "Scripts" / "pip.exe"
        else:
            return self.venv_path / "bin" / "pip"
    
    def get_python_path(self):
        """Get path to Python executable in virtual environment"""
        if self.is_windows:
            return self.venv_path / "Scripts" / "python.exe"
        else:
            return self.venv_path / "bin" / "python"
    
    def install_dependencies(self):
        """Install Python dependencies"""
        print("Installing Python dependencies...")
        
        pip_path = self.get_pip_path()
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            print("Error: requirements.txt not found!")
            return False
        
        try:
            subprocess.run([
                str(pip_path), "install", "-r", str(requirements_file)
            ], check=True)
            print("Python dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error installing dependencies: {e}")
            return False
    
    def install_frontend_deps(self):
        """Install frontend dependencies"""
        print("Installing frontend dependencies...")
        
        frontend_path = self.project_root / "frontend"
        if not frontend_path.exists():
            print("Frontend directory not found, skipping...")
            return
        
        os.chdir(frontend_path)
        
        try:
            # Check if npm is available
            subprocess.run(["npm", "--version"], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("npm not found. Please install Node.js first.")
            return False
        
        try:
            subprocess.run(["npm", "install"], check=True)
            print("Frontend dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error installing frontend dependencies: {e}")
            return False
        finally:
            os.chdir(self.project_root)
    
    def create_directories(self):
        """Create necessary project directories"""
        print("Creating project directories...")
        
        directories = [
            "data/uploads",
            "data/temp", 
            "reports/generated",
            "logs"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            
            # Create .gitkeep file for empty directories
            gitkeep_path = dir_path / ".gitkeep"
            if not gitkeep_path.exists():
                gitkeep_path.touch()
        
        print("Project directories created!")
    
    def create_env_file(self):
        """Create .env file from template if it doesn't exist"""
        env_file = self.project_root / ".env"
        env_example = self.project_root / ".env.example"
        
        if not env_file.exists() and env_example.exists():
            print("Creating .env file from template...")
            with open(env_example, 'r') as src:
                content = src.read()
            
            with open(env_file, 'w') as dst:
                dst.write(content)
            
            print("Created .env file. Please update it with your configuration.")
        else:
            print(".env file already exists or template not found.")
    
    def run_backend_server(self):
        """Run the backend API server"""
        print("Starting backend API server...")
        
        python_path = self.get_python_path()
        api_file = self.project_root / "backend" / "api" / "main.py"
        
        os.chdir(self.project_root)
        
        try:
            subprocess.run([str(python_path), str(api_file)], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error running backend server: {e}")
        except KeyboardInterrupt:
            print("\nBackend server stopped.")
    
    def run_frontend_dev(self):
        """Run frontend development server"""
        print("Starting frontend development server...")
        
        frontend_path = self.project_root / "frontend"
        if not frontend_path.exists():
            print("Frontend directory not found!")
            return
        
        os.chdir(frontend_path)
        
        try:
            subprocess.run(["npm", "run", "dev"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error running frontend server: {e}")
        except KeyboardInterrupt:
            print("\nFrontend server stopped.")
        finally:
            os.chdir(self.project_root)
    
    def run_desktop_app(self):
        """Run the desktop application"""
        print("Starting desktop application...")
        
        python_path = self.get_python_path()
        desktop_app = self.project_root / "desktop" / "main" / "app.py"
        
        os.chdir(self.project_root)
        
        try:
            subprocess.run([str(python_path), str(desktop_app)], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error running desktop app: {e}")
        except KeyboardInterrupt:
            print("\nDesktop application closed.")
    
    def run_tests(self):
        """Run test suite"""
        print("Running tests...")
        
        python_path = self.get_python_path()
        
        os.chdir(self.project_root)
        
        try:
            subprocess.run([str(python_path), "-m", "pytest", "tests/"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error running tests: {e}")
    
    def full_setup(self):
        """Perform full development setup"""
        print("=== AI Data Analyst Development Setup ===\n")
        
        self.create_virtual_env()
        self.create_directories()
        self.create_env_file()
        
        if self.install_dependencies():
            print("\nBackend setup completed successfully!")
        
        if self.install_frontend_deps():
            print("\nFrontend setup completed successfully!")
        
        print("\n=== Setup Complete! ===")
        print("\nNext steps:")
        print("1. Update .env file with your configuration")
        print("2. Run 'python scripts/dev_setup.py --run-api' to start backend")
        print("3. Run 'python scripts/dev_setup.py --run-frontend' to start frontend")
        print("4. Run 'python scripts/dev_setup.py --run-desktop' to start desktop app")


def main():
    parser = argparse.ArgumentParser(description="AI Data Analyst Development Setup")
    parser.add_argument("--setup", action="store_true", help="Perform full setup")
    parser.add_argument("--install-deps", action="store_true", help="Install Python dependencies")
    parser.add_argument("--install-frontend", action="store_true", help="Install frontend dependencies")
    parser.add_argument("--run-api", action="store_true", help="Run backend API server")
    parser.add_argument("--run-frontend", action="store_true", help="Run frontend dev server")
    parser.add_argument("--run-desktop", action="store_true", help="Run desktop application")
    parser.add_argument("--run-tests", action="store_true", help="Run test suite")
    
    args = parser.parse_args()
    
    setup = DevSetup()
    
    if args.setup:
        setup.full_setup()
    elif args.install_deps:
        setup.create_virtual_env()
        setup.install_dependencies()
    elif args.install_frontend:
        setup.install_frontend_deps()
    elif args.run_api:
        setup.run_backend_server()
    elif args.run_frontend:
        setup.run_frontend_dev()
    elif args.run_desktop:
        setup.run_desktop_app()
    elif args.run_tests:
        setup.run_tests()
    else:
        # Default: show help
        parser.print_help()
        print("\nFor full setup, run: python scripts/dev_setup.py --setup")


if __name__ == "__main__":
    main()
