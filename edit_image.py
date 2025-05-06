#!/usr/bin/env python3
from base64      import b64decode
from datetime    import datetime
from openai      import OpenAI, NOT_GIVEN
from EMConstants import *
from FileUtils   import deserializeJsonFromFile

import argparse, os, re, sys, textwrap, time

#*------------------------------------------*
#* Load config file and parse command line. *
#*------------------------------------------*
config_data = deserializeJsonFromFile(EM_CONFIG_FILE)
parser      = argparse.ArgumentParser(
  prog            = 'edit_image.py',
  formatter_class = argparse.RawDescriptionHelpFormatter,
  description     = textwrap.dedent('''\
    Sends image and a prompt to OpenAI to create an edited or extended new 
    image. Writes the generated image(s) to output and response details to stdout.'''))

parser.add_argument('image', type=argparse.FileType('rb'),
                    help='Image to edit.')

parser.add_argument('-m', '--mask', metavar='mask', type=argparse.FileType('rb'), default=NOT_GIVEN,
                    help='Edit mask file path.')

parser.add_argument('-p', '--prompt', metavar='file', type=argparse.FileType('r'), default=sys.stdin,
                    help='File with the description of the desired image. Default=stdin.')

parser.add_argument('-o', '--output', metavar='output', type=str, default='./output',
                    help='Output image file path, default="%(default)s".')

parser.add_argument('-c', '--count', type=int, choices=range(1, 11), default=1, metavar='{1-10}',
                    help='Number of images to generate, default="%(default)s".')

parser.add_argument('--model', choices=['dall-e-2', 'gpt-image-1'], default='dall-e-2',
                    help='OpenAI image model, default="%(default)s".')

# 'quality' arrives in OpenAI v1.76.0 along with multiple input images.
# parser.add_argument('-q', '--quality', choices=['auto', 'high', 'medium', 'low'], default='auto',
#                     help='Quality of the generated image(s), default="%(default)s".')

parser.add_argument('--size', choices=['auto', '256x256', '512x512', '1024x1024', '1536x1024', '1024x1536'], default='1024x1024',
                    help='Size of the generated image(s), default="%(default)s".')

args = parser.parse_args()

#*---------------------------------------------------*
#* Strip output format file extension from file name *
#* (we will add it later) and verify output folder.  *
#*---------------------------------------------------*
output_format = 'png'
output_dir    = os.path.dirname(args.output)  or '.'
output_file   = os.path.basename(args.output) or os.path.basename(parser.get_default('output'))
output_base   = re.split(f'(?i).{output_format}$', output_file)[0]

if not os.path.isdir(output_dir):
  parser.error(f'--output directory "{output_dir}" not found.')

#*-----------------------------*
#* Send the request to OpenAI. *
#*-----------------------------*
client       = OpenAI(api_key = config_data[OPEN_AI][API_KEY])
prompt       = ''.join(args.prompt.readlines())
request_time = datetime.now().astimezone().strftime("%b %d %Y %-H:%M:%S %Z")
start_time   = time.time()
response     = client.images.edit(
  image           = args.image,
  prompt          = prompt, 
  mask            = args.mask,
  model           = args.model, 
  n               = args.count,
  # quality         = args.quality,
  response_format = 'b64_json' if args.model == 'dall-e-2' else NOT_GIVEN,
  size            = args.size
)
seconds      = time.time() - start_time
elapsed_time = "%02d:%02d" %(int(seconds//60),int(seconds%60))

#*----------------------------------------*
#* Print results and save output file(s). *
#*----------------------------------------*
print(f'''\
Request Time:  {request_time}
Image Model:   {args.model}
Elapsed Time:  {elapsed_time}''')

if hasattr(response, 'usage'): print(f'''
Input Tokens:  {response.usage['input_tokens']}
Output Tokens: {response.usage['output_tokens']}                                     
Tokens:        {response.usage['total_tokens']}''')
  
tag = "Image File:    " if args.count == 1 else "Image Files:   "

for i in range(1, args.count+1):
  ofindex = f'-{i}' if not (i == 1 and args.count == 1) else ''
  ofpath  = os.path.join(output_dir, "%s%s.%s" %(output_base, ofindex, output_format))

  with open(ofpath, "wb") as f:
    f.write(b64decode(response.data[i-1].b64_json))

  print(f'{tag}{ofpath}')

  if i == 1: tag = " " * len(tag)
