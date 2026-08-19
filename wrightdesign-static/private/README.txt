This directory holds the contact form's rate-limit counters.

It MUST NOT be reachable over HTTP. Upload it as a sibling of public_html
(i.e. one level above the document root), so that the layout on the server is:

    /home/youraccount/
      ├── private/          <- this directory, not web-accessible
      │     └── ratelimit/
      └── public_html/      <- the document root

If your host will not let you write above the document root, move it inside
public_html and rely on the "RedirectMatch 404 ^/private/" rule in .htaccess —
but the sibling layout above is the safer arrangement.

Permissions: the web server user needs read+write here (0700 is created
automatically). Nothing in here is worth backing up; it is safe to delete.
