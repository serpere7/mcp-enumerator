import asyncio
import argparse

from fastmcp import Client

RED = "\033[91m"
GREEN = "\033[92m"
CYAN = "\033[96m"
RESET = "\033[0m"

EXAMPLES = """
Examples:

  Enumerate server capabilities:
    python3 mcp_enum.py \\
      --ip 10.10.10.10 \\
      --port 8080 \\
      --proto http \\
      --enum

  Query a resource:
    python3 mcp_enum.py \\
      --ip 10.10.10.10 \\
      --port 8080 \\
      --proto http \\
      --resource get_access_logs

  Query a template:
    python3 mcp_enum.py \\
      --ip 10.10.10.10 \\
      --port 8080 \\
      --proto http \\
      --template "quantity://bananas"

  Execute a tool:
    python3 mcp_enum.py \\
      --ip 10.10.10.10 \\
      --port 8080 \\
      --proto http \\
      --tool store_password \\
      --tool-args password=hunter2 platform=gmail
"""


parser = argparse.ArgumentParser(
    description="Information Disclosure MCP enumeration tool.",
    epilog=EXAMPLES,
    formatter_class=argparse.RawDescriptionHelpFormatter
)

parser.add_argument(
    "--ip",
    required=True,
    help="Target IP address"
)

parser.add_argument(
    "--port",
    required=True,
    help="MCP port"
)

parser.add_argument(
    "--proto",
    required=True,
    choices=["http", "https"],
    help="Protocol to use (http or https)"
)

# Only ONE action should be supplied
group = parser.add_mutually_exclusive_group(required=True)

group.add_argument(
    "--enum",
    action="store_true",
    help=(
        "Enumerate available MCP resources, templates, and tools.\n"
        "Example: --enum"
    )
)

group.add_argument(
    "--resource",
    help=(
        "Resource to query.\n"
        "Example: --resource access_logs"
    )
)

group.add_argument(
    "--template",
    help=(
        "Template URI to query.\n"
        "Examples:\n"
        "  --template 'quantity://bananas'"
    )
)

group.add_argument(
    "--tool",
    help=(
        "Tool to execute.\n"
        "Example: --tool store_password"
    )
)

parser.add_argument(
    "--tool-args",
    nargs="*",
    help=(
        "Tool arguments in key=value format.\n"
        "Example:\n"
        "  --tool-args password=hunter2 platform=gmail"
    )
)

args = parser.parse_args()


def print_separator():
    print(f"{RED}{'-' * 60}{RESET}")


async def enumerate_server(client):

    try:
        resources = await client.list_resources()
    except Exception as e:
        resources = []
        print(f"[-] Failed to enumerate resources: {e}")

    try:
        resource_templates = await client.list_resource_templates()
    except Exception as e:
        resource_templates = []
        print(f"[-] Failed to enumerate resource templates: {e}")

    try:
        tools = await client.list_tools()
    except Exception as e:
        tools = []
        print(f"[-] Failed to enumerate tools: {e}")

    # --------------------------------------------------
    # RESOURCES
    # --------------------------------------------------
    print_separator()
    print(f"{RED}Resources:{RESET}")
    print_separator()

    if resources:

        for resource in resources:

            try:
                print(f"{GREEN}[+] {resource.name}{RESET}")
            except:
                print("Unknown resource name")

            try:
                if resource.description:
                    print(resource.description.strip())
            except:
                pass

            try:
                if hasattr(resource, "uri"):
                    print(f"URI: {CYAN}{resource.uri}{RESET}")
            except:
                pass

            print()

    else:
        print("No resources discovered.\n")

    # --------------------------------------------------
    # RESOURCE TEMPLATES
    # --------------------------------------------------
    print_separator()
    print(f"{RED}Resource Templates:{RESET}")
    print_separator()

    if resource_templates:

        for template in resource_templates:

            try:
                print(f"{GREEN}[+] {template.uriTemplate}{RESET}")
            except:
                print("Unknown template")

            try:
                if template.description:
                    print(template.description.strip())
            except:
                pass

            # Try to print template parameters
            try:
                arguments = getattr(template, "arguments", None)

                if arguments:
                    print("\nKeyword arguments:")

                    for arg in arguments:
                        arg_name = getattr(arg, "name", "unknown")
                        arg_desc = getattr(arg, "description", "")

                        print(f"{arg_name} -- {arg_desc}")

            except:
                pass

            print()

    else:
        print("No resource templates discovered.\n")

    # --------------------------------------------------
    # TOOLS
    # --------------------------------------------------
    print_separator()
    print(f"{RED}Tools:{RESET}")
    print_separator()

    if tools:

        for tool in tools:

            try:
                properties = tool.inputSchema.get("properties", {})
                params = list(properties.keys())

                print(f"{GREEN}[+] {tool.name}({','.join(params)}){RESET}")

            except:
                print(tool.name)

            try:
                if tool.description:
                    print(tool.description.strip())
            except:
                pass

            print()

    else:
        print("No tools discovered.\n")


async def main():

    server_url = f"{args.proto}://{args.ip}:{args.port}/mcp/"

    print(f"[+] Connecting to: {server_url}")

    try:
        client = Client(server_url)

    except Exception as e:
        raise ValueError(
            "Failed to create MCP client. "
            "Must specify --ip, --port, and --proto."
        ) from e

    async with client:

        # --------------------------------------------------
        # ENUMERATION
        # --------------------------------------------------
        if args.enum:

            await enumerate_server(client)

        # --------------------------------------------------
        # RESOURCE QUERY
        # --------------------------------------------------
        elif args.resource:

            try:
                print(f"[+] Querying resource: {args.resource}")

                result = await client.read_resource(f"resource://{args.resource}")

                print("\n[+] Result:")
                print(result)

            except Exception as e:
                print(f"[-] Resource query failed: {e}")

        # --------------------------------------------------
        # TEMPLATE QUERY
        # --------------------------------------------------
        elif args.template:

            try:
                print(f"[+] Querying template: {args.template}")

                result = await client.read_resource(args.template)

                print("\n[+] Result:")
                print(result)

            except Exception as e:
                print(f"[-] Template query failed: {e}")

        # --------------------------------------------------
        # TOOL EXECUTION
        # --------------------------------------------------
        elif args.tool:

            tool_kwargs = {}

            # Parse key=value pairs
            if args.tool_args:

                for item in args.tool_args:

                    if "=" not in item:
                        print(f"[-] Invalid tool argument format: {item}")
                        return

                    key, value = item.split("=", 1)
                    tool_kwargs[key] = value

            try:
                print(f"[+] Executing tool: {args.tool}")
                print(f"[+] Tool arguments: {tool_kwargs}")

                result = await client.call_tool(
                    args.tool,
                    tool_kwargs
                )

                print("\n[+] Result:")
                print(result)

            except Exception as e:
                print(f"[-] Tool execution failed: {e}")


asyncio.run(main())
