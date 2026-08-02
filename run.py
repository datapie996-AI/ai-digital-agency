#!/usr/bin/env python
"""
Nexus Operator Console Entry Point

Official application entry point for the Nexus AI Operating System.
Starts the Nexus Operator Console which communicates exclusively with the Nexus Kernel.
"""

import sys

# Force UTF-8 output so business names scraped from Google Maps that contain
# characters outside the Windows console codec (cp1252) print without raising
# UnicodeEncodeError.
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

from nexus.kernel.kernel import NexusKernel
from nexus.operator.console import OperatorConsole


def main() -> None:
    """Main entry point for the Nexus Operator Console."""
    print("Initializing Nexus AI Operating System...")
    
    # Initialize the kernel
    kernel = NexusKernel()
    kernel.start()
    
    # Initialize the operator console
    console = OperatorConsole()
    
    # Main console loop
    while True:
        try:
            # Display system status from kernel
            status = kernel.get_status()
            print(f"\nNexus Status: {status['kernel_status'].upper()}")
            
            # Get available commands from kernel
            commands = kernel.get_available_commands()
            print("\nAvailable Commands:")
            for i, cmd in enumerate(commands, 1):
                print(f"  {i}. {cmd.replace('_', ' ').title()}")
            print("  0. Exit")
            
            # Get user input
            choice = input("\nSelect an option: ").strip()
            
            if choice == "0" or choice.lower() == "exit":
                print("Shutting down Nexus...")
                kernel.shutdown()
                break
            
            # Validate input
            try:
                choice_idx = int(choice) - 1
                if choice_idx < 0 or choice_idx >= len(commands):
                    print("Invalid selection. Please try again.")
                    continue
                    
                selected_command = commands[choice_idx]
                
                # Handle special commands that need additional input
                if selected_command == "discover_businesses":
                    print("\nBusiness Discovery")
                    print("-" * 20)
                    country = input("Country: ").strip()
                    if not country:
                        print("Country is required.")
                        continue
                        
                    region = input("Region (optional): ").strip() or None
                    city = input("City: ").strip()
                    if not city:
                        print("City is required.")
                        continue
                        
                    category = input("Business Category: ").strip()
                    if not category:
                        print("Business Category is required.")
                        continue
                        
                    try:
                        max_results = int(input("Maximum Results (default 10): ").strip() or "10")
                    except ValueError:
                        max_results = 10
                    
                    # Import here to avoid circular dependencies
                    from nexus.employees.lead_discovery.models import LeadDiscoveryRequest
                    
                    # Create request object
                    payload = LeadDiscoveryRequest(
                        country=country,
                        region=region,
                        city=city,
                        business_category=category,
                        max_results=max_results
                    )
                elif selected_command == "system_status":
                    payload = None
                else:
                    # For view_employees, view_platforms, view_connectors
                    payload = None
                
                # Dispatch command to kernel
                print(f"\nExecuting: {selected_command.replace('_', ' ').title()}...")
                result = kernel.dispatch_command(selected_command, payload)
                
                # Display results
                print("\nResults:")
                print("-" * 40)
                if isinstance(result, dict):
                    if result.get("status") == "error":
                        print(f"Error: {result.get('message', 'Unknown error')}")
                    elif "message" in result:
                        print(result["message"])
                    else:
                        # Pretty print the result
                        for key, value in result.items():
                            if key != "status":
                                print(f"{key.replace('_', ' ').title()}: {value}")
                else:
                    print(result)
                    
            except ValueError:
                print("Invalid input. Please enter a number.")
            except Exception as e:
                print(f"An error occurred: {e}")
                
        except KeyboardInterrupt:
            print("\n\nShutting down Nexus...")
            kernel.shutdown()
            break
        except EOFError:
            print("\n\nShutting down Nexus...")
            kernel.shutdown()
            break


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)