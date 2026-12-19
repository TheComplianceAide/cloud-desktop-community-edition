using './main.bicep'

param prefix = 'avd-lab'
param location = 'eastus2'
param addressSpace = '10.77.0.0/16'
param sessionSubnetPrefix = '10.77.10.0/24'
param logRetentionDays = 30
param sessionLimit = 4
