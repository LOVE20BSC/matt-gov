# 错误目录（自动生成）

由 `matt-gov/script/check_errors.py` 生成，请勿手工编辑。
本地优先：每个模块维护自己的错误声明，目录只提供汇总视图，不作为源码依赖。
表格按仓库和签名分组，接口列出每个本地声明位置。
回滚位置不会提交（重构时行号会变化）；需要查看时运行 `--sites`。

| 仓库 | 签名 | 选择器 | 接口 | 声明数 |
| --- | --- | --- | --- | --- |
| action | `ActionMaxJoinAmountExceeded(uint256,uint256,uint256)` | `0x2de9248d` | `IGroupJoinErrors` | 1 |
| action | `ActionNotCreated(address,uint256)` | `0x36c193ae` | `IActionExecutorErrors` | 1 |
| action | `ActionTokenNotLOVE20Token(address)` | `0xb9b66640` | `IGroupServiceExecutorErrors` | 1 |
| action | `AlreadyCreated(address,uint256)` | `0xca699de2` | `IActionExecutorErrors` | 1 |
| action | `AlreadyInOtherGroup(uint256,uint256,uint256)` | `0x246d0493` | `IGroupJoinErrors` | 1 |
| action | `BatchLengthMismatch(uint256,uint256)` | `0x81b5b207` | `IActionExecutorErrors` | 1 |
| action | `BelowMinJoinAmount(uint256,uint256)` | `0x21bb7f42` | `IGroupJoinErrors` | 1 |
| action | `DeactivationLockedInActivatedPhase(uint256,uint256)` | `0x0bc61bc3` | `IGroupManagerErrors` | 1 |
| action | `DescriptionTooLong(uint256,uint256)` | `0x71a24cf3` | `IGroupActionExecutorErrors`, `IGroupManagerErrors` | 2 |
| action | `DistributionOverflow(uint256,uint256)` | `0x81281d08` | `IGroupPartnersErrors` | 1 |
| action | `DuplicateMemberId(uint256)` | `0x1a494813` | `IGroupPartnersErrors` | 1 |
| action | `DuplicateVerificationKey(uint256,uint256)` | `0x55317718` | `IGroupJoinErrors` | 1 |
| action | `GroupAlreadyActivated(uint256)` | `0xe36ee043` | `IGroupManagerErrors` | 1 |
| action | `GroupNotActive(uint256)` | `0xd28fa9ad` | `IGroupManagerErrors` | 1 |
| action | `GroupNotExist(uint256)` | `0xfeddf96a` | `IGroupManagerErrors`, `IGroupMemberRelationErrors`, `IGroupServiceExecutorErrors` | 3 |
| action | `GroupOwnerExternalQuotaRejected(uint256,uint256)` | `0xa3e7b03c` | `IGroupJoinErrors` | 1 |
| action | `GroupOwnerParentAssignmentRejected(uint256)` | `0xa0bb5381` | `IGroupMemberRelationErrors` | 1 |
| action | `GroupVerificationAlreadyComplete(uint256,uint256)` | `0xec3ddd72` | `IGroupActionVerifyErrors` | 1 |
| action | `GroupVerificationNotRequired(uint256,uint256)` | `0xbb078e34` | `IGroupActionVerifyErrors` | 1 |
| action | `InexactJoinTokenTransfer(uint256,uint256)` | `0x783aa4d5` | `IGroupJoinErrors` | 1 |
| action | `InexactStakeTransfer(uint256,uint256)` | `0xde542e3d` | `IGroupManagerErrors` | 1 |
| action | `InsufficientCallbackGas(uint256,uint256)` | `0x588700c7` | `IGroupJoinErrors`, `IGroupManagerErrors` | 2 |
| action | `InsufficientProviderQuota(uint256,uint256,uint256,uint256)` | `0x868bf413` | `IGroupJoinErrors` | 1 |
| action | `InsufficientStakeReserve(address,uint256,uint256)` | `0xcb0c249f` | `IGroupManagerErrors` | 1 |
| action | `InvalidCreationDataEncoding()` | `0x4cfe97aa` | `ILpExecutorErrors` | 1 |
| action | `InvalidCreationDataLength(uint256,uint256)` | `0xcae1c43e` | `IGroupServiceExecutorErrors`, `ILpExecutorErrors` | 2 |
| action | `InvalidGroupActionCreationData(uint256)` | `0xb1fbb483` | `IGroupActionExecutorErrors` | 1 |
| action | `InvalidGroupJoinCallbackFlags(uint8)` | `0x94fe246e` | `IGroupJoinErrors` | 1 |
| action | `InvalidGroupJoinExecutor(address,uint256,address)` | `0x71836aba` | `IGroupJoinErrors` | 1 |
| action | `InvalidGroupManagerExecutor(address,uint256,address)` | `0x0896f595` | `IGroupManagerErrors` | 1 |
| action | `InvalidJoinTokenAddress(address)` | `0x214e6bbd` | `IGroupJoinErrors` | 1 |
| action | `InvalidJoinTokenFactory(address,address)` | `0x17318f81` | `ILpExecutorErrors` | 1 |
| action | `InvalidMaxJoinAmountRatio(uint256)` | `0x1b42d872` | `IGroupActionExecutorErrors` | 1 |
| action | `InvalidQuotaTokenAddress(address)` | `0xbfa39896` | `IGroupJoinErrors` | 1 |
| action | `InvalidRatioForPublicVerifier(uint256)` | `0x790182dd` | `IGroupServiceExecutorErrors` | 1 |
| action | `InvalidVerifierPunishmentRatio(uint256)` | `0x85b55622` | `IGroupActionExecutorErrors` | 1 |
| action | `InvalidVoteDataLength(uint256,uint256)` | `0x29a6cba7` | `IGroupActionExecutorErrors` | 1 |
| action | `JoinNotOpen(address,uint256,uint256,uint256)` | `0x81013803` | `IGroupJoinErrors`, `ILpExecutorErrors` | 2 |
| action | `MemberRewardPoolEmpty(address,uint256)` | `0x86b94627` | `IActionExecutorErrors` | 1 |
| action | `MemberRewardRoundedToZero(address,uint256,uint256)` | `0xd632d7c1` | `IActionExecutorErrors` | 1 |
| action | `MemberSelfParentAssignmentRejected(uint256)` | `0x3f476c8e` | `IGroupMemberRelationErrors` | 1 |
| action | `NoOutstandingVerifierStake(uint256)` | `0x15fefc37` | `IGroupActionVerifyErrors` | 1 |
| action | `NoVerificationFields(address,uint256)` | `0xff69c567` | `IGroupJoinErrors` | 1 |
| action | `NotGroupJoin(address)` | `0xa40754b9` | `IGroupJoinExecutorErrors` | 1 |
| action | `NotGroupManager(address)` | `0x9a7b7d3e` | `IGroupManagerExecutorErrors` | 1 |
| action | `NotGroupOwner(uint256)` | `0x54a55079` | `IGroupManagerErrors`, `IGroupServiceExecutorErrors` | 2 |
| action | `NotJoined(address,uint256,uint256)` | `0x847d1a6f` | `IGroupJoinErrors`, `ILpExecutorErrors` | 2 |
| action | `NotMemberOwner(uint256)` | `0x33393244` | `IActionExecutorErrors` | 1 |
| action | `NotSubmit(address)` | `0x3c7708ea` | `IActionExecutorErrors` | 1 |
| action | `NotVote(address)` | `0x20edde6a` | `IActionExecutorErrors` | 1 |
| action | `OriginScoresEmpty()` | `0xaafa066e` | `IGroupActionVerifyErrors` | 1 |
| action | `ParentNotInGroup(uint256,uint256)` | `0xc7a85bf1` | `IGroupMemberRelationErrors` | 1 |
| action | `PartnerActionsLimitExceeded(address,uint256,uint256,uint256)` | `0x0b355a83` | `IGroupPartnersErrors` | 1 |
| action | `PartnerArrayLengthMismatch(uint256,uint256)` | `0x6c65664f` | `IGroupPartnersErrors` | 1 |
| action | `PartnerIsGroupId(uint256,uint256)` | `0xd9060356` | `IGroupPartnersErrors` | 1 |
| action | `PartnerRewardAlreadyMinted(address,uint256,uint256,uint256,uint256,uint256)` | `0x2568cbf6` | `IGroupServiceExecutorErrors` | 1 |
| action | `PhaseNotStarted(uint256,uint256)` | `0xbea26bb5` | `IGroupManagerErrors` | 1 |
| action | `ProposalRewardStillClaimable(address,uint256,uint256)` | `0x51db46f5` | `IActionExecutorErrors` | 1 |
| action | `ProviderIncentiveRatioExceeded(uint256,uint256,uint256)` | `0xb17f46ff` | `IGroupServiceExecutorErrors` | 1 |
| action | `ProviderNotInGroup(uint256,uint256,uint256)` | `0x6dde364d` | `IGroupJoinErrors` | 1 |
| action | `ProviderQuotaInUse(uint256,address,uint256)` | `0xbb755222` | `IGroupJoinErrors` | 1 |
| action | `ProviderRewardAlreadyMinted(address,uint256,uint256,uint256,uint256,uint256)` | `0xdd14d516` | `IGroupServiceExecutorErrors` | 1 |
| action | `ProviderSourceConflict(uint256,uint256,uint256)` | `0xf950fa72` | `IGroupJoinErrors` | 1 |
| action | `ProviderTraceDepthExceeded(uint256,uint256)` | `0x7eb39ba5` | `IGroupActionExecutorErrors` | 1 |
| action | `QuotaArrayLengthMismatch(uint256,uint256)` | `0x4a0b0bf7` | `IGroupJoinErrors` | 1 |
| action | `QuotaMemberIsGroupOwner(uint256)` | `0x1c797969` | `IGroupJoinErrors` | 1 |
| action | `QuotaMemberIsProvider(uint256)` | `0x3791977c` | `IGroupJoinErrors` | 1 |
| action | `QuotaNotGranted(uint256,uint256,uint256)` | `0x6ce01173` | `IGroupJoinErrors` | 1 |
| action | `RewardAlreadyMinted(address,uint256,uint256,uint256)` | `0xf41a3e9f` | `IActionExecutorErrors` | 1 |
| action | `RewardArraysLengthMismatch(uint256,uint256)` | `0xe91d3a16` | `IGroupServiceExecutorErrors` | 1 |
| action | `RoundAfterMintWindow(uint256,uint256)` | `0x45297019` | `IActionExecutorErrors` | 1 |
| action | `RoundBeforeActionCreated(uint256,uint256)` | `0x1edd1ded` | `IActionExecutorErrors` | 1 |
| action | `RoundNotStarted(uint256,uint256)` | `0xea74f32b` | `IActionExecutorErrors` | 1 |
| action | `ScoreCountExceeded(uint256,uint256,uint256)` | `0xc6f0561d` | `IGroupActionVerifyErrors` | 1 |
| action | `ScoreLimitExceeded(uint256,uint256,uint256)` | `0x743bbb84` | `IGroupActionVerifyErrors` | 1 |
| action | `StartIndexMismatch(uint256,uint256)` | `0xdadbe49c` | `IGroupActionVerifyErrors` | 1 |
| action | `TooManyMemberRewardActions(uint256,uint256)` | `0xf14f9af4` | `IActionExecutorErrors` | 1 |
| action | `TooManyPartners(uint256,uint256)` | `0x7965cd6f` | `IGroupPartnersErrors` | 1 |
| action | `TooManyProviderIncentiveRatios(uint256,uint256)` | `0x3b8c85d9` | `IGroupServiceExecutorErrors` | 1 |
| action | `TooManyRewards(uint256,uint256)` | `0xd4950650` | `IGroupServiceExecutorErrors` | 1 |
| action | `TooManyVerificationEntries(uint256,uint256)` | `0x60eec811` | `IGroupJoinErrors` | 1 |
| action | `TooManyVerificationValues(uint256,uint256)` | `0x4097cdca` | `IGroupJoinErrors` | 1 |
| action | `TotalProviderIncentiveRatioExceeded(uint256,uint256)` | `0x1db99144` | `IGroupServiceExecutorErrors` | 1 |
| action | `UnexpectedVoteData()` | `0xfad300e6` | `IGroupServiceExecutorErrors`, `ILpExecutorErrors` | 2 |
| action | `UnknownSourceAction(address,uint256)` | `0x6ea46b42` | `IGroupPartnersErrors` | 1 |
| action | `VerificationDescriptionTooLong(uint256,uint256,uint256)` | `0xb9e185d5` | `IGroupJoinErrors` | 1 |
| action | `VerificationInfoLengthMismatch(uint256,uint256)` | `0xe5b734dc` | `IGroupJoinErrors` | 1 |
| action | `VerificationKeyEmpty(uint256)` | `0x018dba2b` | `IGroupJoinErrors` | 1 |
| action | `VerificationKeyTooLong(uint256,uint256,uint256)` | `0xcbe7d4ac` | `IGroupJoinErrors` | 1 |
| action | `VerificationValueEmpty(uint256)` | `0x05fe72ca` | `IGroupJoinErrors` | 1 |
| action | `VerificationValueTooLong(uint256,uint256,uint256)` | `0x762fe301` | `IGroupJoinErrors` | 1 |
| action | `VerificationValuesNotAllowedOnAppend()` | `0x8868f271` | `IGroupJoinErrors` | 1 |
| action | `VerifierCandidateHasNoVotes(uint256,uint256)` | `0xad1c42e5` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierCandidateHasVotes(uint256,uint256)` | `0x25141a1c` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierCandidateStillListed(uint256)` | `0x54551848` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierDutiesPending(uint256,uint256)` | `0xd3bea3ba` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierLeadingCurrentRound(uint256,uint256)` | `0x1f2d4c12` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierNotCandidate(uint256)` | `0xbb2a4366` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierNotElected(uint256,uint256)` | `0x068d9c34` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierOverdue(uint256,uint256)` | `0xc5743f3f` | `IGroupActionVerifyErrors` | 1 |
| action | `VerifierStakeUnsettled(uint256)` | `0xd5f5f733` | `IGroupActionVerifyErrors` | 1 |
| action | `WithdrawAmountExceeded(uint256,uint256)` | `0xbffdd230` | `IGroupJoinErrors`, `ILpExecutorErrors` | 2 |
| action | `WithdrawBelowMinJoinAmount(uint256,uint256)` | `0xe8f123af` | `IGroupJoinErrors` | 1 |
| action | `ZeroActionTokenAddress()` | `0x95bf90a9` | `IGroupServiceExecutorErrors` | 1 |
| action | `ZeroEffectiveJoinAmount(address,uint256,uint256)` | `0xcf075bed` | `IActionExecutorErrors` | 1 |
| action | `ZeroFinalScore(address,uint256,uint256)` | `0xd4553417` | `IActionExecutorErrors` | 1 |
| action | `ZeroGroupId()` | `0x32002782` | `IGroupJoinErrors` | 1 |
| action | `ZeroJoinTokenAddress()` | `0x8a1b296f` | `IGroupJoinErrors`, `ILpExecutorErrors` | 2 |
| action | `ZeroMinJoinAmount()` | `0x155083e4` | `IGroupActionExecutorErrors` | 1 |
| action | `ZeroOwnerRewardRemaining(uint256)` | `0xed5fd4bb` | `IGroupServiceExecutorErrors` | 1 |
| action | `ZeroParentId()` | `0x30beee2b` | `IGroupMemberRelationErrors` | 1 |
| action | `ZeroParticipationAmount()` | `0x4ae8f898` | `IGroupJoinErrors`, `ILpExecutorErrors` | 2 |
| action | `ZeroPartnerRatio(uint256)` | `0x233b5924` | `IGroupPartnersErrors` | 1 |
| action | `ZeroPartnerReward(uint256,uint256,uint256)` | `0x7b35b55e` | `IGroupServiceExecutorErrors` | 1 |
| action | `ZeroProviderReward(uint256,uint256,uint256)` | `0x0b279307` | `IGroupServiceExecutorErrors` | 1 |
| action | `ZeroQuotaAmount(uint256)` | `0xb88ef067` | `IGroupJoinErrors` | 1 |
| action | `ZeroQuotaTokenAddress()` | `0xa28ad690` | `IGroupJoinErrors` | 1 |
| action | `ZeroRewardWeight(address,uint256,uint256)` | `0x7a448f07` | `IActionExecutorErrors` | 1 |
| core | `AirdropAlreadyClaimed(address,address)` | `0x3349f079` | `IAirdropDistributorErrors` | 1 |
| core | `BoostCapExceeded(address,uint256,uint256,uint256)` | `0x837ed964` | `IStakeErrors` | 1 |
| core | `BoostStakeNotCleared(address,uint256)` | `0x74dbf1bd` | `IStakeErrors` | 1 |
| core | `CallbackExecutorNotContract(address)` | `0x22447ca3` | `ISubmitErrors` | 1 |
| core | `ClaimRoundNotReached(address,uint256,uint256)` | `0xff978a22` | `IAirdropDistributorErrors` | 1 |
| core | `ClaimableFromRoundTooEarly(uint256,uint256)` | `0x3c2e0188` | `IAirdropDistributorErrors` | 1 |
| core | `CreationDataTooLarge(uint256,uint256)` | `0x30240586` | `ISubmitErrors` | 1 |
| core | `DeadlineExpired(uint256)` | `0xbc3088ef` | `IStakeErrors` | 1 |
| core | `DetailsTooLong(uint256,uint256)` | `0x8be47d4d` | `ISubmitErrors` | 1 |
| core | `DistributorNotContract(address)` | `0x7c7610b0` | `ILaunchErrors` | 1 |
| core | `GovPowerUsed(address,uint256,uint256)` | `0x490ef536` | `IStakeErrors` | 1 |
| core | `InexactTokenTransfer(address,uint256,uint256)` | `0xc1a4db95` | `IStakeErrors` | 1 |
| core | `InsufficientGovPower(address,uint256,uint256,uint256)` | `0x05a013db` | `ISubmitErrors` | 1 |
| core | `InsufficientLaunchCount(uint256,uint256,uint256)` | `0x750e6e06` | `ILaunchErrors` | 1 |
| core | `InvalidDistributorDataLength(uint256,uint256)` | `0xecd41092` | `IAirdropDistributorErrors` | 1 |
| core | `InvalidPromisedWaitingPhases(uint256,uint256,uint256)` | `0x50a046ad` | `IStakeErrors` | 1 |
| core | `InvalidProof()` | `0x09bde339` | `IAirdropDistributorErrors` | 1 |
| core | `InvalidTokenSymbolCharacters()` | `0x7e279c58` | `ILaunchErrors` | 1 |
| core | `InvalidTokenSymbolLength(uint256,uint256)` | `0x18a4669e` | `ILaunchErrors` | 1 |
| core | `LaunchCountLimitExceeded(address,uint256,uint256)` | `0x9affae33` | `ILaunchErrors` | 1 |
| core | `MaxSupplyBelowInitialSupply(uint256,uint256)` | `0xdce94538` | `ILOVE20TokenErrors` | 1 |
| core | `MaxSupplyExceeded(uint256,uint256)` | `0xea058246` | `ILOVE20TokenErrors` | 1 |
| core | `MemberAlreadySubmitted(address,uint256,uint256)` | `0xc3487d0d` | `ISubmitErrors` | 1 |
| core | `MemberHasNoVote(address,uint256,uint256)` | `0x8fde7ba3` | `IMintErrors` | 1 |
| core | `MemberRewardAlreadyMinted(address,uint256,uint256)` | `0xc157061f` | `IMintErrors` | 1 |
| core | `MemberRewardPoolEmpty(address,uint256)` | `0x86b94627` | `IMintErrors` | 1 |
| core | `MemberRewardRoundedToZero(address,uint256,uint256)` | `0xd632d7c1` | `IMintErrors` | 1 |
| core | `MergeWaitingPeriodNotElapsed(uint256,uint256)` | `0x682d0d2e` | `IStakeErrors` | 1 |
| core | `NameAlreadyExists(uint256)` | `0x2350ee53` | `IMemberNFTErrors` | 1 |
| core | `NameEmpty()` | `0x1ff3ed9d` | `IMemberNFTErrors` | 1 |
| core | `NameInvalidCharacters()` | `0x9954195a` | `IMemberNFTErrors` | 1 |
| core | `NameTooLong(uint256,uint256)` | `0x243cf1c9` | `IMemberNFTErrors` | 1 |
| core | `NoStakedBoost(address,uint256)` | `0x3262de5b` | `IStakeErrors` | 1 |
| core | `NoStakedLiquidity(address,uint256)` | `0x42b29552` | `IStakeErrors` | 1 |
| core | `NotLaunchContract(address)` | `0x78654bfe` | `IAirdropDistributorErrors` | 1 |
| core | `NotMemberOwner(uint256)` | `0x33393244` | `ILaunchErrors`, `IMintErrors`, `IStakeErrors`, `ISubmitErrors`, `IVoteErrors` | 5 |
| core | `NotMintContract(address)` | `0x3ab9a846` | `ILaunchErrors` | 1 |
| core | `NotMinter(address)` | `0x361c31f2` | `ILOVE20TokenErrors` | 1 |
| core | `NotProposalExecutor(address,address)` | `0x62c18d2e` | `IMintErrors` | 1 |
| core | `NotSnapshotUriUpdater(address,uint256)` | `0x52ed8447` | `IAirdropDistributorErrors` | 1 |
| core | `NotVoteContract(address)` | `0x2d4ffecc` | `IMintErrors` | 1 |
| core | `PairCreationFailed(address)` | `0x90fa4b05` | `ILaunchErrors` | 1 |
| core | `PairMissing(address)` | `0xeabd8816` | `IStakeErrors` | 1 |
| core | `ParentTokenNotRegistered(address)` | `0x7201021d` | `ILaunchErrors` | 1 |
| core | `PhaseNotStarted(uint256,uint256)` | `0xbea26bb5` | `IPhaseErrors` | 1 |
| core | `PromisedWaitingPhasesDecreased(uint256,uint256)` | `0x80336ded` | `IStakeErrors` | 1 |
| core | `PromisedWaitingPhasesRewritten(address,uint256,uint256,uint256)` | `0xf2be37f2` | `IStakeErrors` | 1 |
| core | `ProposalAlreadySubmitted(address,uint256,uint256)` | `0x9dcaa584` | `ISubmitErrors` | 1 |
| core | `ProposalBelowThreshold(address,uint256,uint256,uint256,uint256)` | `0xbdf55b4f` | `IMintErrors` | 1 |
| core | `ProposalIdsEmpty()` | `0x46b9908e` | `IVoteErrors` | 1 |
| core | `ProposalNotFound(address,uint256)` | `0x8e1a32af` | `ISubmitErrors` | 1 |
| core | `ProposalNotSubmitted(address,uint256,uint256)` | `0x354f9b03` | `IVoteErrors` | 1 |
| core | `ProposalPoolEmpty(address,uint256)` | `0x11b384c6` | `IMintErrors` | 1 |
| core | `ProposalRewardAlreadyCancelled(address,uint256,uint256)` | `0x27d80902` | `IMintErrors` | 1 |
| core | `ProposalRewardAlreadyMinted(address,uint256,uint256)` | `0xece01b78` | `IMintErrors` | 1 |
| core | `ProposalRewardRoundedToZero(address,uint256,uint256)` | `0xf6f9f8c8` | `IMintErrors` | 1 |
| core | `ProposalVoteAmountsLengthMismatch(uint256,uint256)` | `0xc1eadb2b` | `IVoteErrors` | 1 |
| core | `ProtocolFeeRatioNotBelowLpRatio(uint256,uint256)` | `0x1444ba17` | `IStakeErrors` | 1 |
| core | `RoundNotCurrent(uint256,uint256)` | `0x1b1fc95c` | `IMintErrors`, `ISubmitErrors`, `IVoteErrors` | 3 |
| core | `RoundNotEnded(uint256)` | `0x652d87c5` | `IMintErrors` | 1 |
| core | `RoundNotStarted(uint256,uint256)` | `0xea74f32b` | `IStakeErrors` | 1 |
| core | `ShareExceedsRemaining(uint256,uint256)` | `0x079c232c` | `IAirdropDistributorErrors` | 1 |
| core | `SnapshotUriEmpty()` | `0xdd461fc3` | `IAirdropDistributorErrors` | 1 |
| core | `SnapshotUriTooLong(uint256,uint256)` | `0xf2f9c2c9` | `IAirdropDistributorErrors` | 1 |
| core | `SourceEqualsTarget(uint256)` | `0xbbef66e9` | `ILaunchErrors`, `IStakeErrors` | 2 |
| core | `StakeNotStarted()` | `0xcd329a46` | `IStakeErrors` | 1 |
| core | `SubmitRoundFull(address,uint256,uint256)` | `0x0fe6aa6e` | `ISubmitErrors` | 1 |
| core | `SwapFeeRatiosConsumeTheWholeAmount(uint256,uint256)` | `0x8a727c00` | `IStakeErrors` | 1 |
| core | `TargetPromisedWaitingPhasesTooShort(uint256,uint256)` | `0xe393d50b` | `IStakeErrors` | 1 |
| core | `TitleEmpty()` | `0x5d0ff12d` | `ISubmitErrors` | 1 |
| core | `TitleTooLong(uint256,uint256)` | `0x83dc6558` | `ISubmitErrors` | 1 |
| core | `TokenAlreadyConfigured(address)` | `0x54d67cef` | `IAirdropDistributorErrors` | 1 |
| core | `TokenNameEmpty()` | `0x0d7673b5` | `ILaunchErrors` | 1 |
| core | `TokenNameTooLong(uint256,uint256)` | `0x312f5772` | `ILaunchErrors` | 1 |
| core | `TokenNotConfigured(address)` | `0xa5be5e0f` | `IAirdropDistributorErrors` | 1 |
| core | `TokenNotRegistered(address)` | `0xddef98d7` | `ILaunchErrors`, `IMintErrors`, `IStakeErrors` | 3 |
| core | `TokenSymbolAlreadyExists(bytes32)` | `0x98f23aa3` | `ILaunchErrors` | 1 |
| core | `TokenSymbolEmpty()` | `0xf09ce013` | `ILaunchErrors` | 1 |
| core | `TokenSymbolTooLong(uint256,uint256)` | `0xb77a560d` | `ILaunchErrors` | 1 |
| core | `UnlockRoundNotReached(uint256,uint256)` | `0x39cb81ec` | `IStakeErrors` | 1 |
| core | `UnstakeAlreadyRequested(address,uint256)` | `0xe8e88f47` | `IStakeErrors` | 1 |
| core | `UnstakeNotRequested(address,uint256)` | `0x44357cd8` | `IStakeErrors` | 1 |
| core | `VoteDataLengthMismatch(uint256,uint256)` | `0x1b25029d` | `IVoteErrors` | 1 |
| core | `VoteLimitExceeded(address,uint256,uint256,uint256,uint256)` | `0xb60c38d3` | `IVoteErrors` | 1 |
| core | `ZeroBoostAmount()` | `0xbbaa8875` | `IStakeErrors` | 1 |
| core | `ZeroCount()` | `0x047b9cec` | `ILaunchErrors` | 1 |
| core | `ZeroDistributorAddress()` | `0x71702079` | `ILOVE20TokenErrors`, `ILaunchErrors` | 2 |
| core | `ZeroExecutorAddress()` | `0x0d539350` | `ISubmitErrors` | 1 |
| core | `ZeroGovPower(address,uint256)` | `0xf497ff62` | `IVoteErrors` | 1 |
| core | `ZeroInitialSupply()` | `0x9243dc6c` | `ILOVE20TokenErrors` | 1 |
| core | `ZeroLiquidityMinted()` | `0xf4791324` | `IStakeErrors` | 1 |
| core | `ZeroLpFeeRatio()` | `0x7d3a91cd` | `IStakeErrors` | 1 |
| core | `ZeroMerkleRoot()` | `0x9266ee62` | `IAirdropDistributorErrors` | 1 |
| core | `ZeroParentTokenAmount()` | `0xe6e1b13a` | `IStakeErrors` | 1 |
| core | `ZeroPhaseNumber()` | `0x6f27204f` | `IPhaseErrors` | 1 |
| core | `ZeroRecipientAddress()` | `0xceef9857` | `IMintErrors` | 1 |
| core | `ZeroTokenAmount()` | `0x82c4a8c9` | `IStakeErrors` | 1 |
| core | `ZeroTotalGovPower(address)` | `0xff732877` | `ISubmitErrors` | 1 |
| core | `ZeroVoteAmount(address,uint256,uint256)` | `0x0164ed89` | `IVoteErrors` | 1 |
| group-chat | `ActionNotExist(address,uint256)` | `0x9c0f73f0` | `IGroupActionChatManagerErrors` | 1 |
| group-chat | `AdminIdsLimitExceeded(uint256,uint256,uint256)` | `0x2ffd6226` | `IGroupAdminErrors` | 1 |
| group-chat | `AlreadyManaged(uint256)` | `0xcd0d3eb5` | `IManagerBaseErrors` | 1 |
| group-chat | `BanRejected(uint256,uint256,address)` | `0x8b4c2330` | `IGroupChatErrors` | 1 |
| group-chat | `BanSourceFailed(uint256,address)` | `0x0200c8c5` | `IGroupChatErrors` | 1 |
| group-chat | `BanVoteWeightSourceUnavailable(uint256,address)` | `0x76befc7f` | `IGovVotedBanSourceErrors` | 1 |
| group-chat | `ChatAlreadyActivated(uint256)` | `0x7dd7c968` | `IGroupChatErrors` | 1 |
| group-chat | `ChatNotActivated(uint256)` | `0xba67ced4` | `IGroupChatErrors` | 1 |
| group-chat | `ContentEmpty()` | `0x85a5c617` | `IGroupChatErrors` | 1 |
| group-chat | `ContentTooLong(uint256,uint256)` | `0x9f588bb4` | `IGroupChatErrors` | 1 |
| group-chat | `DuplicateMemberId(uint256)` | `0x1a494813` | `IGovVotedBanSourceErrors`, `IGroupAdminErrors`, `IGroupChatBanListErrors`, `IGroupChatErrors`, `IGroupMemberErrors` | 5 |
| group-chat | `GroupNotExist(uint256)` | `0xfeddf96a` | `IGovVotedBanSourceErrors`, `IGroupAdminErrors`, `IGroupChatBanListErrors`, `IGroupChatErrors`, `IGroupMemberErrors` | 5 |
| group-chat | `ManagerGroupNameUnavailable()` | `0x4a6464df` | `IManagerBaseErrors` | 1 |
| group-chat | `MentionAllUnauthorized(uint256,uint256)` | `0x340c79cd` | `IGroupChatErrors` | 1 |
| group-chat | `MessageNotFound(uint256,uint256)` | `0xf90c4bc6` | `IGroupChatErrors` | 1 |
| group-chat | `NotGroupOperator(uint256,uint256)` | `0x20e5d297` | `IGroupAdminErrors`, `IGroupChatBanListErrors`, `IGroupChatErrors`, `IGroupMemberErrors` | 4 |
| group-chat | `NotGroupOwner(uint256)` | `0x54a55079` | `IGroupChatErrors` | 1 |
| group-chat | `NotMemberOwner(uint256)` | `0x33393244` | `IGovVotedBanSourceErrors`, `IGroupChatErrors` | 2 |
| group-chat | `PhaseNotStarted(uint256,uint256)` | `0xbea26bb5` | `IGroupChatErrors` | 1 |
| group-chat | `PluginNotContract(address)` | `0x54752274` | `IGroupChatErrors` | 1 |
| group-chat | `PostingNotAllowed(uint256)` | `0x27dcd12b` | `IGroupChatErrors` | 1 |
| group-chat | `QuotedMessageNotFound(uint256,uint256)` | `0xaeb2440f` | `IGroupChatErrors` | 1 |
| group-chat | `Reentrant()` | `0xed3ba6a6` | `IGroupChatErrors` | 1 |
| group-chat | `ScopeRejected(uint256,uint256,address)` | `0x425c5f1a` | `IGroupChatErrors` | 1 |
| group-chat | `ScopeSourceFailed(uint256,address)` | `0x3b5866a6` | `IGroupChatErrors` | 1 |
| group-chat | `SourceNotContract(address)` | `0x05dbf84e` | `IGroupChatErrors` | 1 |
| group-chat | `TokenNotLOVE20(address)` | `0x518fd31e` | `IManagerBaseErrors` | 1 |
| group-chat | `TooManyMentionedSenderIds(uint256,uint256)` | `0x3f1035e9` | `IGroupChatErrors` | 1 |
| group-chat | `UnexpectedManagerERC721Received(address,address,uint256)` | `0x4cf3a76b` | `IManagerBaseErrors` | 1 |
| group-chat | `VoteNotFound(uint256,uint256,uint256)` | `0x4f90f748` | `IGovVotedBanSourceErrors` | 1 |
| group-chat | `VoteUnchanged(uint256,uint256,uint256)` | `0x96c2cbe9` | `IGovVotedBanSourceErrors` | 1 |
| group-chat | `ZeroTargetSenderId()` | `0x16f52684` | `IGovVotedBanSourceErrors`, `IGroupChatBanListErrors` | 2 |
| group-chat | `ZeroVoteWeight(uint256,uint256)` | `0xbeffc593` | `IGovVotedBanSourceErrors` | 1 |
| libs | `InvalidKeyOrder(uint256,uint256)` | `0xc7a2002f` | `IOrderedHistoryIndexErrors` | 1 |
| periphery | `AmountExceeded(uint256,uint256)` | `0xb97c056b` | `ILOVE20HubErrors` | 1 |
| periphery | `DeadlineExpired(uint256)` | `0xbc3088ef` | `ILOVE20HubErrors` | 1 |
| periphery | `IdenticalTokens(address)` | `0xcd8207e4` | `ILOVE20HubErrors` | 1 |
| periphery | `InexactTokenTransfer(address,uint256,uint256)` | `0xc1a4db95` | `ILOVE20HubErrors` | 1 |
| periphery | `InsufficientLiquidity(uint256,uint256)` | `0xa17e11d5` | `ILOVE20HubErrors` | 1 |
| periphery | `InsufficientLiquidityShares(uint256,uint256)` | `0x5fa062d8` | `ILOVE20HubErrors` | 1 |
| periphery | `InvalidPromisedWaitingPhases(uint256,uint256,uint256)` | `0x50a046ad` | `ILOVE20HubErrors` | 1 |
| periphery | `NativeInputUnsupported(address)` | `0xe7aa3ef7` | `ILOVE20HubErrors` | 1 |
| periphery | `NativeRefundFailed()` | `0x8520d710` | `ILOVE20HubErrors` | 1 |
| periphery | `NativeTokenSenderRejected(address)` | `0xbcabaee4` | `ILOVE20HubErrors` | 1 |
| periphery | `PairMissing(address)` | `0xeabd8816` | `ILOVE20HubErrors` | 1 |
| periphery | `PairWithoutLiquidity(address,address)` | `0x97bd8b02` | `ILOVE20HubErrors` | 1 |
| periphery | `PromisedWaitingPhasesMismatch(uint256,uint256)` | `0x9b62eecf` | `ILOVE20HubErrors` | 1 |
| periphery | `ProtocolFeeRatioNotBelowLpRatio(uint256,uint256)` | `0x1444ba17` | `ILOVE20HubErrors` | 1 |
| periphery | `SwapFeeRatiosConsumeTheWholeAmount(uint256,uint256)` | `0x8a727c00` | `ILOVE20HubErrors` | 1 |
| periphery | `SwapFeeSumBreaksTheClosedForm(uint256,uint256)` | `0x42ca8a54` | `ILOVE20HubErrors` | 1 |
| periphery | `TokenNotRegistered(address)` | `0xddef98d7` | `ILOVE20HubErrors` | 1 |
| periphery | `WrappedNativeAsToken(address)` | `0x12b8aac2` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroDesiredAmounts()` | `0x58689fe5` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroLpFeeRatio()` | `0x7d3a91cd` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroNativeTokenAmount()` | `0x5b95f03b` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroRecipientAddress()` | `0xceef9857` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroSwapOutput()` | `0x0e42b339` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroTokenAAddress()` | `0x09143d0c` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroTokenAddress()` | `0x6b093aad` | `ILOVE20HubErrors` | 1 |
| periphery | `ZeroTokenBAddress()` | `0x6863c1f0` | `ILOVE20HubErrors` | 1 |
| tools | `ArrayLengthMismatch(uint256,uint256)` | `0xfa5dbe08` | `IBatchTransferErrors` | 1 |
| tools | `ERC20AllowanceQueryFailed(address,address,address,bytes32,uint256)` | `0xa4d60177` | `IBatchTransferErrors` | 1 |
| tools | `ERC20BalanceQueryFailed(address,address,bytes32,uint256)` | `0x649527fb` | `IBatchTransferErrors` | 1 |
| tools | `ERC20InsufficientAllowance(address,address,address,uint256,uint256)` | `0x9cb4340e` | `IBatchTransferErrors` | 1 |
| tools | `ERC20InsufficientBalance(address,address,uint256,uint256)` | `0xac083e30` | `IBatchTransferErrors` | 1 |
| tools | `ERC20InvalidReturn(address,uint256,address,uint256,bytes32,uint256)` | `0x7ebea543` | `IBatchTransferErrors` | 1 |
| tools | `ERC20TransferFailed(address,uint256,address,uint256,bytes32,uint256)` | `0x9184d70c` | `IBatchTransferErrors` | 1 |
| tools | `EmptyBatch()` | `0xc2e5347d` | `IBatchTransferErrors` | 1 |
| tools | `NativeTransferFailed(uint256,address,uint256,bytes32,uint256)` | `0xdbe37f79` | `IBatchTransferErrors` | 1 |
| tools | `NativeValueMismatch(uint256,uint256)` | `0xbc760cfe` | `IBatchTransferErrors` | 1 |
| tools | `TokenNotContract(address)` | `0x18aca2db` | `IBatchTransferErrors` | 1 |
| tools | `ZeroAmount(uint256)` | `0x9af70448` | `IBatchTransferErrors` | 1 |
| tools | `ZeroGasLimit()` | `0x3e267f95` | `IBatchTransferErrors` | 1 |
| tools | `ZeroRecipient(uint256)` | `0xef28bd44` | `IBatchTransferErrors` | 1 |

合计：326 条声明，272 个唯一签名。
