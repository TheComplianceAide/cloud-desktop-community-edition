targetScope = 'resourceGroup'

@description('A 3–15 character deployment prefix, starting with a lowercase letter and ending with a lowercase letter or digit. Separate words with hyphens.')
@minLength(3)
@maxLength(15)
param prefix string

@description('An Azure commercial region offering AVD metadata, Standard NAT Gateway, and Log Analytics.')
param location string = resourceGroup().location

@description('IPv4 CIDR for the dedicated AVD network. Check for overlapping ranges before deployment.')
param addressSpace string = '10.77.0.0/16'

@description('IPv4 CIDR inside addressSpace for the session hosts.')
param sessionSubnetPrefix string = '10.77.10.0/24'

@description('Log Analytics workspace retention in days. Additional retention can incur charges.')
@minValue(30)
@maxValue(730)
param logRetentionDays int = 30

@description('Maximum concurrent sessions allocated to each session host. Size and load-test separately.')
@minValue(1)
@maxValue(50)
param sessionLimit int = 4

var subnetName = 'session-hosts'
var tags = {
  workload: 'azure-desktop'
  managedBy: 'bicep'
}

resource nsg 'Microsoft.Network/networkSecurityGroups@2024-05-01' = {
  name: '${prefix}-session-nsg'
  location: location
  tags: tags
  properties: {
    securityRules: [
      {
        name: 'Deny-Initiated-Inbound'
        properties: {
          description: 'No listening ports. Use AVD reverse connect and Azure management tooling instead.'
          priority: 100
          direction: 'Inbound'
          access: 'Deny'
          protocol: '*'
          sourcePortRange: '*'
          destinationPortRange: '*'
          sourceAddressPrefix: '*'
          destinationAddressPrefix: '*'
        }
      }
    ]
  }
}

resource egressIp 'Microsoft.Network/publicIPAddresses@2024-05-01' = {
  name: '${prefix}-nat-ip'
  location: location
  tags: tags
  sku: {
    name: 'Standard'
    tier: 'Regional'
  }
  properties: {
    publicIPAllocationMethod: 'Static'
    publicIPAddressVersion: 'IPv4'
  }
}

resource nat 'Microsoft.Network/natGateways@2024-05-01' = {
  name: '${prefix}-nat'
  location: location
  tags: tags
  sku: {
    name: 'Standard'
  }
  properties: {
    idleTimeoutInMinutes: 4
    publicIpAddresses: [
      {
        id: egressIp.id
      }
    ]
  }
}

// This VNet belongs to this deployment; do not add unrelated subnets to it.
resource network 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: '${prefix}-vnet'
  location: location
  tags: tags
  properties: {
    addressSpace: {
      addressPrefixes: [
        addressSpace
      ]
    }
    subnets: [
      {
        name: subnetName
        properties: {
          addressPrefix: sessionSubnetPrefix
          defaultOutboundAccess: false
          networkSecurityGroup: {
            id: nsg.id
          }
          natGateway: {
            id: nat.id
          }
        }
      }
    ]
  }
}

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: '${prefix}-logs'
  location: location
  tags: tags
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: logRetentionDays
    features: {
      enableLogAccessUsingOnlyResourcePermissions: true
      disableLocalAuth: true
    }
  }
}

resource desktops 'Microsoft.DesktopVirtualization/hostPools@2024-04-03' = {
  name: '${prefix}-pool'
  location: location
  tags: tags
  properties: {
    friendlyName: 'Pooled Windows desktops'
    hostPoolType: 'Pooled'
    preferredAppGroupType: 'Desktop'
    loadBalancerType: 'BreadthFirst'
    maxSessionLimit: sessionLimit
    startVMOnConnect: false
    validationEnvironment: false
    // Microsoft-managed AVD brokering, not direct VM inbound access.
    publicNetworkAccess: 'Enabled'
  }
}

resource appGroup 'Microsoft.DesktopVirtualization/applicationGroups@2024-04-03' = {
  name: '${prefix}-desktop'
  location: location
  tags: tags
  properties: {
    friendlyName: 'Windows desktop'
    applicationGroupType: 'Desktop'
    hostPoolArmPath: desktops.id
  }
}

resource workspace 'Microsoft.DesktopVirtualization/workspaces@2024-04-03' = {
  name: '${prefix}-workspace'
  location: location
  tags: tags
  properties: {
    friendlyName: 'Azure desktop workspace'
    applicationGroupReferences: [
      appGroup.id
    ]
    publicNetworkAccess: 'Enabled'
  }
}

var poolCategories = [
  'AgentHealthStatus'
  'Checkpoint'
  'Connection'
  'Error'
  'HostRegistration'
  'Management'
]
var groupCategories = [
  'Checkpoint'
  'Error'
  'Management'
]
var workspaceCategories = [
  'Checkpoint'
  'Error'
  'Feed'
  'Management'
]

resource poolDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'avd-to-log-analytics'
  scope: desktops
  properties: {
    workspaceId: logs.id
    logAnalyticsDestinationType: 'Dedicated'
    logs: [for category in poolCategories: {
      category: category
      enabled: true
    }]
  }
}

resource groupDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'avd-to-log-analytics'
  scope: appGroup
  properties: {
    workspaceId: logs.id
    logAnalyticsDestinationType: 'Dedicated'
    logs: [for category in groupCategories: {
      category: category
      enabled: true
    }]
  }
}

resource workspaceDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'avd-to-log-analytics'
  scope: workspace
  properties: {
    workspaceId: logs.id
    logAnalyticsDestinationType: 'Dedicated'
    logs: [for category in workspaceCategories: {
      category: category
      enabled: true
    }]
  }
}

output deploymentRegion string = location
output virtualNetworkId string = network.id
output sessionSubnetId string = '${network.id}/subnets/${subnetName}'
output networkSecurityGroupId string = nsg.id
output natGatewayId string = nat.id
output hostPoolId string = desktops.id
output desktopApplicationGroupId string = appGroup.id
output workspaceId string = workspace.id
output logAnalyticsWorkspaceId string = logs.id
