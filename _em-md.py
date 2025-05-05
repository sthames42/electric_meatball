#!/usr/bin/env python3
from datetime    import datetime
from openai      import OpenAI
from EMConstants import *
from FileUtils   import deserializeJsonFromFile

import argparse, textwrap, sys, time

#*-------------------------------------------------------------*
#* parse_args - Return command line arguments from `argparse`. *
#*-------------------------------------------------------------*
def parse_args(config_data):
  parser = argparse.ArgumentParser(
    prog            = '_em-md.py',
    formatter_class = argparse.RawDescriptionHelpFormatter,
    description     = textwrap.dedent('''\
      Takes prompt input from stdin (default), sends it to OpenAI, and writes
      the Markdown response to stdout.'''),
    epilog          = textwrap.dedent('''\
      Markdown output includes the input prompt, the AI response, and a table 
      of response details including the model, tokens, and elapsed time.'''))
  
  parser.add_argument('-i', '--input', metavar='file', type=argparse.FileType(), default=sys.stdin,
                      help='prompt input text file. Default=stdin.')
  
  parser.add_argument('-m', '--model', metavar='model', type=str, default=config_data[OPEN_AI][MODEL],
                      help='OpenAI model, default="%(default)s".')
  
  parser.add_argument('-t', '--title', metavar='title', type=str, required=True, 
                      help='markdown title (#) text.')

  return parser.parse_args();

#*------------------------------------*
#* Send prompt to OpenAI and generate *
#* markdown output with the response. *
#*------------------------------------*
config_data  = deserializeJsonFromFile(EM_CONFIG_FILE)
args         = parse_args(config_data)
client       = OpenAI(api_key = config_data[OPEN_AI][API_KEY])
prompt       = ''.join(args.input.readlines())
messages     = [{ ROLE: USER, CONTENT: prompt }]
request_time = datetime.now().astimezone().strftime("%b %d %Y %-H:%M:%S %Z")
start_time   = time.time()
response     = client.chat.completions.create(model=args.model, messages=messages)
seconds      = time.time() - start_time
elapsed_time = "{0}:{1}".format(int(seconds//60),int(seconds%60))

print(f'''\
# {args.title}

| | |
|-|-|
| Request Time | {request_time} |
| Model        | {response.model} |
| Tokens       | {response.usage.total_tokens} |
| Elapsed Time | {elapsed_time} |

## Prompt 

{prompt}

## AI Response

{response.choices[0].message.content}
''')
