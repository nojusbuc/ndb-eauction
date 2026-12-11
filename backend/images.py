# Auction images: generated pictures and uploaded photos, stored in MongoDB GridFS.
import hashlib

import gridfs

from db import db

# GridFS is MongoDB's way of storing files. A file is split into chunks of 255 KB (collection fs.chunks)
# and its metadata (length, contentType, our auctionId) goes into fs.files. Because of the chunks,
# a file can even be bigger than the 16 MB document limit. The auction only keeps the file ids.
fs = gridfs.GridFS(db)


def make_image(seed):
    """A unique picture for every auction, like a GitHub default avatar: a 5x5 grid of squares,
    mirrored left to right. An MD5 hash of the seed (the auction id) decides the colour and
    which squares are filled, so every auction gets a slightly different picture."""
    h = hashlib.md5(seed.encode()).digest()  # 16 bytes
    hue = h[0] * 360 // 256  # byte 0: colour
    squares = []
    for row in range(5):
        for col in range(3):  # left half + middle column, the right half is a mirror copy
            if h[1 + row * 3 + col] % 2:  # bytes 1..15: is this square filled?
                for x in {col, 4 - col}:
                    squares.append(f'<rect x="{20 + x * 40}" y="{20 + row * 40}" width="40" height="40"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
           f'<rect width="240" height="240" fill="hsl({hue},60%,92%)"/>'
           f'<g fill="hsl({hue},55%,45%)" shape-rendering="crispEdges">{"".join(squares)}</g></svg>')
    return svg.encode()


def save_image(data, content_type, auction_id):
    """Store an image in GridFS and return its id as a string (like the other references)."""
    return str(fs.put(data, content_type=content_type, auctionId=auction_id))
