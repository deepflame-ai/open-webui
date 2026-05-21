FROM kitware/paraviewweb:pvw-v5.6.0-osmesa

# The base image's default entrypoint expects a full /pvw launcher deployment.
# For this service we run ParaViewWeb Visualizer directly with pvpython.
COPY scripts/start-visualizer.sh /opt/deepflame/start-visualizer.sh
RUN chmod +x /opt/deepflame/start-visualizer.sh

EXPOSE 8093
ENTRYPOINT ["/opt/deepflame/start-visualizer.sh"]
