# Working python-webjars example

1. Why?: https://www.baeldung.com/maven-webjars
1. Webjars downloaded from: https://mvnrepository.com/artifact/org.webjars.npm
   1. Click on jar file link to download file into apps/ws/src/ws/webjars
1. Webjar contents have format:
   1. META-INF/resources/webjars/{web jar package}/{version}/dist/
1. After setup can use everything:
   1. https://vuetifyjs.com/en/components/all/#containment
1. Try locally:
   1. Clone project.
   1. In clone dir:
      ```bash
      uv sync --all-packages
      uv run --package ws python apps/ws/src/ws/main.py
      ```
   1. Navigate in browser: http://localhost:9000/index.html


# Example Files:

| Files                         | Description                          |
|-------------------------------|--------------------------------------|
| apps/ws/src/ws/main.py        | Webserver app                        | 
| apps/ws/src/ws/webjars        | Directory containing downloaded jars | 
| apps/ws/src/ws/web/index.html | Example page using vuetifyjs         |

1. apps/ws/src/ws/main.py
   1. Mounts unzipped jar to /webjars path
   1. Mounts whole jar, even though we only really need a couple css and js files from each.
   
# Production page files:

| Files              | Size  |
|--------------------|-------|
| vue.global.prod.js | 164K  | 
| vuetify.min.css    | 642K  | 
| vuetify.min.js     | 642K  |

# Development page files:

| File            | Size   |
|-----------------|--------|
| vue.global.js   | 586K   | 
| vuetify.css     | 681K   | 
| vuetify.js      | 1,404K |

