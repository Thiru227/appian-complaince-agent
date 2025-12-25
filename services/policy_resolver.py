import logging
from packaging import version

logger = logging.getLogger(__name__)

def resolve_latest_versions(chunks):
    """
    CRITICAL: Filters chunks to ONLY include the highest version of each policy.
    Older versions are completely excluded from the answer generation process.
    """
    try:
        policy_versions = {}
        
        for chunk in chunks:
            policy_name = chunk['policy_name']
            policy_version = chunk['policy_version']
            
            if policy_name not in policy_versions:
                policy_versions[policy_name] = policy_version
            else:
                try:
                    current_ver = version.parse(policy_versions[policy_name])
                    new_ver = version.parse(policy_version)
                    if new_ver > current_ver:
                        policy_versions[policy_name] = policy_version
                except:
                    if policy_version > policy_versions[policy_name]:
                        policy_versions[policy_name] = policy_version
        
        logger.info(f"Latest versions resolved: {policy_versions}")
        
        filtered_chunks = [
            chunk for chunk in chunks
            if chunk['policy_version'] == policy_versions[chunk['policy_name']]
        ]
        
        removed_count = len(chunks) - len(filtered_chunks)
        if removed_count > 0:
            logger.info(f"Filtered out {removed_count} chunks from older policy versions")
        
        return filtered_chunks
        
    except Exception as e:
        logger.error(f"Error resolving policy versions: {str(e)}")
        return chunks