from nexus.kernel.kernel import NexusKernel
from nexus.employees.lead_discovery.models import LeadDiscoveryRequest

kernel = NexusKernel()
kernel.start()
request = LeadDiscoveryRequest(country='Italy', city='Rome', business_category='Restaurant', max_results=3)
result = kernel.dispatch_command('discover_businesses', request)
print('RESULT_COUNT', result.business_count)
print('PROVIDER', result.provider_used)
print('SEARCH_METADATA', result.search_metadata)
