#!/bin/bash
# Create the always-on agent VM: e2-standard-4 (4 vCPU, 16 GB), Debian 12, 50 GB disk, no public ports opened.
# About $98/month on demand in us-central1 (Anthony approved the plan on 2026-10-30).
# Usage: PROJECT=<gcp-project-id> bash vm/create-vm.sh
set -e
: "${PROJECT:?set PROJECT to the Google Cloud project id}"
ZONE=${ZONE:-us-west1-b}
NAME=${NAME:-agent-base}
gcloud services enable compute.googleapis.com --project "$PROJECT"
gcloud compute instances create "$NAME" --project "$PROJECT" --zone "$ZONE" \
  --machine-type e2-standard-4 --image-family debian-12 --image-project debian-cloud \
  --boot-disk-size 50GB --boot-disk-type pd-balanced --shielded-secure-boot \
  --labels purpose=agent-base
echo "Created. Connect: gcloud compute ssh $NAME --project $PROJECT --zone $ZONE"
echo "Then copy this repo there and run: bash vm/bootstrap.sh"
