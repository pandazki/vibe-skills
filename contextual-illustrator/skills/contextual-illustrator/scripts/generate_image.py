#!/usr/bin/env python3
"""Generate or edit images with Python's standard library (Python >= 3.10)."""
import argparse
import base64
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

KEYS = ('OPENAI_API_KEY', 'FAL_KEY', 'OPENROUTER_API_KEY')
MODELS = ('gpt-image-2.6-sunburst', 'gpt-image-2.6-flare', 'gpt-image-2', 'gemini-3-pro')
FAL_SIZES = {'1:1': 'square_hd', '16:9': 'landscape_16_9', '4:3': 'landscape_4_3', '3:2': 'landscape_4_3', '5:4': 'square_hd', '4:5': 'portrait_4_3', '3:4': 'portrait_4_3', '2:3': 'portrait_4_3', '9:16': 'portrait_16_9', '21:9': 'landscape_16_9', 'auto': 'landscape_4_3'}


def load_env_keys():
    keys = {key: os.environ[key] for key in KEYS if os.environ.get(key)}
    candidates = [Path(__file__).resolve().parent.parent / '.env']
    candidates.extend(parent / '.env' for parent in [Path.cwd(), *Path.cwd().parents])
    env_file = next((path for path in candidates if path.is_file()), None)
    if env_file:
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            key, value = key.strip(), value.strip()
            if len(value) > 1 and value[0] == value[-1] and value[0] in '\"\'':
                value = value[1:-1]
            if key in KEYS and value and key not in keys:
                keys[key] = value
    return keys


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('API redirect refused')


def post_json(url, key, body, backend):
    request = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
        'Authorization': f'{"Key" if backend == "fal" else "Bearer"} {key}',
        'Content-Type': 'application/json',
    }, method='POST')
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=300) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise ValueError(f'{backend} returned HTTP {error.code}; check API access, billing, and supported parameters') from None


def parse_args():
    parser = argparse.ArgumentParser(description='Generate images; prefers GPT Image 2.6 Sunburst with OPENAI_API_KEY')
    parser.add_argument('prompt')
    parser.add_argument('--model', choices=MODELS)
    parser.add_argument('--backend', choices=['openai', 'fal', 'openrouter'])
    parser.add_argument('--num-images', type=int, default=1, choices=range(1, 5))
    parser.add_argument('--aspect-ratio', default='1:1', choices=FAL_SIZES)
    parser.add_argument('--output-format', default='png', choices=['png', 'jpeg', 'webp'])
    parser.add_argument('--resolution', default='1K', choices=['1K', '2K', '4K'])
    parser.add_argument('--safety-tolerance', default='4', choices=list('123456'))
    parser.add_argument('--seed', type=int)
    parser.add_argument('--quality', default='high', choices=['low', 'medium', 'high'])
    parser.add_argument('--complexity', choices=['low', 'medium', 'high'])
    parser.add_argument('--image-size')
    parser.add_argument('--image-urls', nargs='+')
    parser.add_argument('--mask-url')
    parser.add_argument('--output-dir', default='.')
    parser.add_argument('--filename-prefix', default='illustration')
    return parser.parse_args()


def route(args, keys):
    if args.backend:
        backend = args.backend
    elif args.model == 'gemini-3-pro':
        backend = 'fal' if keys.get('FAL_KEY') else 'openrouter' if keys.get('OPENROUTER_API_KEY') else 'none'
    elif args.model == 'gpt-image-2':
        backend = 'fal' if keys.get('FAL_KEY') else 'openai' if keys.get('OPENAI_API_KEY') else 'none'
    else:
        backend = next((name for name, key in zip(['openai', 'fal', 'openrouter'], KEYS) if keys.get(key)), 'none')
    if backend == 'none':
        raise ValueError('No API key found. Set OPENAI_API_KEY, FAL_KEY, or OPENROUTER_API_KEY in the environment or .env')
    args.model = args.model or 'gpt-image-2.6-sunburst'
    supported = {'openai': MODELS[:3], 'fal': MODELS, 'openrouter': (MODELS[0], MODELS[1], 'gemini-3-pro')}
    if args.model not in supported[backend]:
        raise ValueError(f'Model {args.model} is not supported by backend {backend}; select a compatible backend explicitly')
    key_name = dict(zip(['openai', 'fal', 'openrouter'], KEYS))[backend]
    if not keys.get(key_name):
        raise ValueError(f'Backend {backend} requires {key_name}')
    if args.mask_url and not args.image_urls:
        raise ValueError('--mask-url requires --image-urls')
    if args.image_urls and len(args.image_urls) > 16:
        raise ValueError('At most 16 input images are supported')
    if args.model == 'gemini-3-pro' and (args.image_urls or args.mask_url):
        raise ValueError('Gemini editing is not supported by this CLI')
    if args.complexity and not args.model.startswith('gpt-image-2.6-'):
        raise ValueError('--complexity requires GPT Image 2.6')
    if backend == 'openrouter' and args.model != 'gemini-3-pro' and (args.mask_url or args.image_size):
        raise ValueError('OpenRouter GPT Image 2.6 does not expose --mask-url or --image-size; use --aspect-ratio')
    return backend, keys[key_name]


def request_body(args, backend):
    if backend == 'openai':
        presets = {'square_hd': '1024x1024', 'landscape_4_3': '1536x1024', 'landscape_16_9': '1536x1024', 'portrait_4_3': '1024x1536', 'portrait_16_9': '1024x1536'}
        if args.image_size:
            size = presets.get(args.image_size, args.image_size)
        elif args.aspect_ratio == 'auto':
            size = 'auto'
        else:
            width, height = map(int, args.aspect_ratio.split(':'))
            size = '1024x1024' if width == height else '1536x1024' if width > height else '1024x1536'
        if size not in ('auto', '1024x1024', '1536x1024', '1024x1536'):
            raise ValueError('OpenAI --image-size must be auto, 1024x1024, 1536x1024, 1024x1536, or a legacy preset')
        body = dict(model=args.model, prompt=args.prompt, n=args.num_images, quality=args.quality, size=size, output_format=args.output_format)
        if args.complexity:
            body['complexity'] = args.complexity
        if args.image_urls:
            body['images'] = [{'image_url': url} for url in args.image_urls]
            if args.mask_url:
                body['mask'] = {'image_url': args.mask_url}
        endpoint = 'images/edits' if args.image_urls else 'images/generations'
        return f'https://api.openai.com/v1/{endpoint}', endpoint, body
    if backend == 'openrouter' and args.model != 'gemini-3-pro':
        body = dict(model='openai/' + args.model, prompt=args.prompt, n=args.num_images, quality=args.quality, output_format=args.output_format, aspect_ratio=args.aspect_ratio, response_format='b64_json')
        if args.image_urls:
            body['input_references'] = [{'type': 'image_url', 'image_url': {'url': url}} for url in args.image_urls]
        if args.complexity:
            body['provider'] = {'options': {'openai': {'complexity': args.complexity}}}
        return 'https://openrouter.ai/api/v1/images', 'images', body
    if backend == 'openrouter':
        prompt = args.prompt + (f' Generate {args.num_images} different variations.' if args.num_images > 1 else '')
        config = {'image_size': args.resolution}
        if args.aspect_ratio != 'auto':
            config['aspect_ratio'] = args.aspect_ratio
        return 'https://openrouter.ai/api/v1/chat/completions', None, dict(model='google/gemini-3-pro-image-preview', messages=[{'role': 'user', 'content': prompt}], modalities=['image', 'text'], image_config=config)
    body = dict(prompt=args.prompt, num_images=args.num_images, output_format=args.output_format)
    if args.model == 'gemini-3-pro':
        endpoint = 'fal-ai/gemini-3-pro-image-preview'
        body.update(aspect_ratio=args.aspect_ratio, resolution=args.resolution, safety_tolerance=args.safety_tolerance)
        if args.seed is not None:
            body['seed'] = args.seed
    else:
        endpoint = ('openai/gpt-image-2.6/' + ('flare' if args.model.endswith('flare') else 'sunburst') + ('/edit' if args.image_urls else '/text-to-image')) if args.model.startswith('gpt-image-2.6-') else 'openai/gpt-image-2/edit' if args.image_urls else 'openai/gpt-image-2'
        body['quality'] = args.quality
        if args.complexity:
            body['reasoning_effort'] = args.complexity
        if args.image_urls:
            body['image_urls'] = args.image_urls
            if args.mask_url:
                body['mask_url'] = args.mask_url
        if not args.image_urls or args.image_size:
            size = args.image_size or FAL_SIZES[args.aspect_ratio]
            if 'x' in size.lower():
                width, height = map(int, size.lower().split('x'))
                size = dict(width=width, height=height)
            body['image_size'] = size
    return f'https://fal.run/{endpoint}', endpoint, body


def main():
    args = parse_args()
    keys = load_env_keys()
    try:
        backend, key = route(args, keys)
        url, endpoint, body = request_body(args, backend)
        print(f'[router] model={args.model} backend={backend}', file=sys.stderr)
        result = post_json(url, key, body, backend)
        description = result.get('description', '')
        if backend == 'openai' or (backend == 'openrouter' and args.model != 'gemini-3-pro'):
            images = result.get('data', [])
            if not images or any(not image.get('b64_json') and not image.get('url') for image in images):
                raise ValueError('OpenAI returned no image data')
            image_urls = [('data:image/' + args.output_format + ';base64,' + image['b64_json']) if image.get('b64_json') else image['url'] for image in images]
        elif backend == 'fal':
            image_urls = [image['url'] for image in result.get('images', [])]
        else:
            choices = result.get('choices', [])
            message = choices[0].get('message', {}) if choices else {}
            image_urls = [image.get('image_url', {}).get('url') for image in message.get('images', [])]
            content = message.get('content', '')
            if isinstance(content, list):
                if not image_urls:
                    image_urls = [part.get('image_url', {}).get('url') for part in content if part.get('type') == 'image_url']
                description = '\n'.join(part.get('text', '') for part in content if part.get('type') == 'text')
            else:
                description = content
        image_urls = [url for url in image_urls if url]
        if not image_urls:
            raise ValueError('Provider returned no images')
        Path(args.output_dir).mkdir(parents=True, exist_ok=True)
        files, urls = [], []
        for index, image_url in enumerate(image_urls):
            suffix = f'_{index + 1}' if len(image_urls) > 1 else ''
            path = os.path.join(args.output_dir, f'{args.filename_prefix}{suffix}.{args.output_format}')
            if image_url.startswith('data:'):
                data = base64.b64decode(image_url.split(',', 1)[1], validate=True)
            else:
                with urllib.request.urlopen(image_url, timeout=300) as response:
                    data = response.read()
                urls.append(image_url)
            Path(path).write_bytes(data)
            files.append(path)
            print(f'[{backend}] Saved: {path}', file=sys.stderr)
        output = dict(backend=backend, model=args.model, files=files, urls=urls, description=description)
        if endpoint:
            output['endpoint'] = endpoint
        print(json.dumps(output, indent=2))
    except Exception as error:
        message = str(error)
        for key in keys.values():
            message = message.replace(key, '[REDACTED]')
        print(f'ERROR: {message}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
