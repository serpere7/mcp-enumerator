# MCP Enumerator

Tool for enumerating MCP server capabilities, resources, prompts, and tools.

This tool began as code given to you in one of the HackTheBox modules on the AI Red Teamer path. I didn't want to have to open the file and adjust the IP:PORT everytime that changed, plus I wanted to have the flexibility of using one file that I don't have to alter to query different MCP servers each with their own resources, templates, etc. Using mcp_enumerator, you can adjust all these things in the arguments of the tool usage.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python3 mcp_enum.py --help  

usage: mcp_enum.py [-h] --ip IP --port PORT --proto {http,https} (--enum | --resource RESOURCE |
                   --template TEMPLATE | --tool TOOL) [--tool-args [TOOL_ARGS ...]]

Information Disclosure MCP enumeration tool.

options:
  -h, --help            show this help message and exit
  --ip IP               Target IP address
  --port PORT           MCP port
  --proto {http,https}  Protocol to use (http or https)
  --enum                Enumerate available MCP resources, templates, and tools. Example: --enum
  --resource RESOURCE   Resource to query. Example: --resource access_logs
  --template TEMPLATE   Template URI to query. Examples: --template 'quantity://bananas'
  --tool TOOL           Tool to execute. Example: --tool store_password
  --tool-args [TOOL_ARGS ...]
                        Tool arguments in key=value format. Example: --tool-args password=hunter2 platform=gmail

Examples:

  Enumerate server capabilities:
    python3 mcp_enum.py \
      --ip 10.10.10.10 \
      --port 8080 \
      --proto http \
      --enum

  Query a resource:
    python3 mcp_enum.py \
      --ip 10.10.10.10 \
      --port 8080 \
      --proto http \
      --resource get_access_logs

  Query a template:
    python3 mcp_enum.py \
      --ip 10.10.10.10 \
      --port 8080 \
      --proto http \
      --template "quantity://bananas"

  Execute a tool:
    python3 mcp_enum.py \
      --ip 10.10.10.10 \
      --port 8080 \
      --proto http \
      --tool store_password \
      --tool-args password=hunter2 platform=gmail

```


![mcp_enum_output](mcp_enum_output.png)

