#!/bin/bash
# bash all.sh SCRATCH "02 03" : renders several episodes one after the other (WORKDIR = SCRATCH/sNN), then their covers
for n in $2;do bash render.sh $n $1/s$n && node cover.js $n;done
